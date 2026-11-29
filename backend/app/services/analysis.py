import random
import re
import time
import unicodedata
from datetime import UTC, datetime
from uuid import UUID

from pydantic import BaseModel, ValidationError

from app.config import Settings
from app.core.analysis_errors import (
    AnalysisLimit,
    ConfigurationError,
    InvalidOutput,
    ProviderBusy,
    ProviderError,
    ProviderInvalidRequest,
    ProviderQuotaExceeded,
    SourceUnavailable,
)
from app.core.exceptions import ApplicationError
from app.repositories.analysis import AnalysisRepository, analysis_lock
from app.repositories.documents import DocumentRepository
from app.schemas.analysis import AnalysisRecord, Eligibility, Extraction, Fact
from app.schemas.documents import PageResult
from app.services.ai_provider import AIProvider
from app.services.analysis_chunks import Chunk, plan, source
from app.services.analysis_diagnostics import (
    log_failure,
    log_success,
    note,
    response_info,
)
from app.services.analysis_merge import merge


def retry_delay(attempt: int, rate_limited: bool = False) -> float:
    # Exponential backoff with jitter. Honor Retry-After up to one minute so
    # that a 429 response does not cause an immediate retry storm.
    base = 10.0 if rate_limited else 1.0
    cap = min(60.0, base * (2 ** (attempt - 1)))
    delay = random.uniform(cap / 2, cap)
    retry_after = (response_info.get() or {}).get("retry_after_seconds")
    if isinstance(retry_after, (int, float)):
        delay = max(delay, min(60.0, retry_after))
    return round(delay, 3)


def verify(
    node: object,
    key: UUID,
    pages: dict[int, PageResult],
    chunk: Chunk,
    eligibility: bool = False,
    path: str = "result",
) -> None:
    if isinstance(node, Fact):
        ev = node.evidence
        if ev.source_document_id != key:
            raise InvalidOutput("wrong_document_id", path)
        if ev.page_number not in pages:
            raise InvalidOutput("invalid_page", path)
        page = pages[ev.page_number]
        if ev.page_number not in chunk or ev.text not in chunk[ev.page_number]:
            if ev.text in page.extracted_text:
                reason = "outside_submitted_chunk"
            elif any(ev.text in p.extracted_text for p in pages.values()):
                reason = "wrong_page"
            else:
                segment = " ".join(chunk.get(ev.page_number, "").split())
                quote = " ".join(ev.text.split())

                def no_punctuation(text: str) -> str:
                    return "".join(
                        c for c in text if not unicodedata.category(c).startswith("P")
                    )

                stripped = no_punctuation(quote)
                reason = (
                    "whitespace_difference"
                    if quote in segment
                    else (
                        "possible_punctuation_difference"
                        if stripped and stripped in no_punctuation(segment)
                        else "excerpt_not_found"
                    )
                )
            raise InvalidOutput(reason, path)
        if ev.text not in page.extracted_text:
            raise InvalidOutput("excerpt_not_found", path)
        if node.value not in ev.text:
            raise InvalidOutput("unsupported_fact", path)
        if ev.additional_evidence:
            raise InvalidOutput("unexpected_extra_citations", path)
        if eligibility and node.status == "inferred":
            raise InvalidOutput("inferred_eligibility", path)
        if (
            node.status != "explicit"
            or page.extraction_method == "ocr"
            or page.warnings
            or ev.confidence < 0.8
        ):
            ev.verification_required = True
    elif isinstance(node, BaseModel):
        for field in type(node).model_fields:
            verify(
                getattr(node, field),
                key,
                pages,
                chunk,
                eligibility or isinstance(node, Eligibility),
                f"{path}.{field}",
            )
    elif isinstance(node, list):
        for i, item in enumerate(node):
            verify(item, key, pages, chunk, eligibility, f"{path}[{i}]")


_FIELDS = {
    k
    for definition in Extraction.model_json_schema()["$defs"].values()
    for k in definition.get("properties", {})
} | set(Extraction.model_fields)


def parse_output(raw: str, key: UUID) -> Extraction:
    text = raw.strip()
    note(content_chars=len(raw), empty=not text)
    if not text:
        raise InvalidOutput("empty_content")
    fenced = re.fullmatch(r"```(?:json)?[ \t]*\r?\n(.*?)\r?\n```", text, re.I | re.S)
    if fenced:
        text = fenced[1]
    try:
        return Extraction.model_validate_json(text, context={"source_id": key})
    except ValidationError as exc:
        errors = exc.errors(
            include_url=False, include_context=False, include_input=False
        )
        invalid_json = errors[0]["type"] == "json_invalid"
        note(json_parse_failed=invalid_json, validation_errors=len(errors))
        # loc may contain keys chosen by the model; redact unknown components.
        details = [
            (
                ".".join(
                    str(k) if isinstance(k, int) or k in _FIELDS else "<unknown>"
                    for k in e["loc"]
                ),
                e["type"],
            )
            for e in errors[:6]
        ]
        raise InvalidOutput(
            "invalid_json" if invalid_json else "schema_mismatch", str(details)
        ) from None


class AnalysisService:
    def __init__(
        self, config: Settings, documents: DocumentRepository, provider: AIProvider
    ):
        self.config = config
        self.documents = documents
        self.results = AnalysisRepository(config.document_storage_dir)
        self.provider = provider

    def get(self, key: UUID) -> AnalysisRecord:
        self.documents.get(key)
        return self.results.get(key)

    def analyze(self, key: UUID) -> AnalysisRecord:
        with analysis_lock(key):
            doc = self.documents.get(key)
            now = datetime.now(UTC)
            record = AnalysisRecord(
                document_id=key,
                provider=self.config.ai_provider,
                model=self.config.ai_model,
                status="processing",
                created_at=now,
                updated_at=now,
                warnings=list(doc.metadata.warnings),
            )
            self.results.put(record)
            try:
                pages = {
                    p.page_number: p for p in doc.pages if p.extracted_text.strip()
                }
                if doc.metadata.processing_status != "completed" or not pages:
                    raise SourceUnavailable()
                if (
                    sum(len(p.extracted_text) for p in pages.values())
                    > self.config.ai_max_input_chars
                ):
                    raise AnalysisLimit()
                chunks = plan(key, pages, self.config.ai_chunk_chars)
                record.total_chunks = len(chunks)
                last_error = None
                for number, chunk in enumerate(chunks, 1):
                    record.current_chunk = number
                    record.updated_at = datetime.now(UTC)
                    self.results.put(record)
                    result = None
                    chunk_attempt_limit = self.config.ai_max_retries + 1
                    for attempt in range(1, chunk_attempt_limit + 1):
                        token = response_info.set({})
                        chunk_error = None
                        should_retry = False
                        try:
                            raw = self.provider.extract(source(key, chunk))
                            result = parse_output(raw, key)
                            verify(result, key, pages, chunk)
                            log_success(
                                self.config, number, attempt, self.config.ai_max_retries
                            )
                        except InvalidOutput as exc:
                            result = None
                            chunk_error = exc
                            temporary = exc.reason in {
                                "empty_content",
                                "invalid_envelope_json",
                                "invalid_envelope_shape",
                                "invalid_json",
                            }
                            should_retry = temporary and attempt < chunk_attempt_limit
                            delay = retry_delay(attempt) if should_retry else None
                            log_failure(
                                self.config,
                                number,
                                exc,
                                attempt=attempt,
                                retry_decision=(
                                    "scheduled"
                                    if should_retry
                                    else "exhausted"
                                    if temporary and self.config.ai_max_retries
                                    else "none"
                                ),
                                temporary=temporary,
                                retries=self.config.ai_max_retries,
                                retry_delay_seconds=delay,
                            )
                        except (ConfigurationError, ProviderError) as exc:
                            temporary = not isinstance(
                                exc, (ProviderInvalidRequest, ProviderQuotaExceeded)
                            )
                            should_retry = temporary and attempt < chunk_attempt_limit
                            delay = (
                                retry_delay(attempt, isinstance(exc, ProviderBusy))
                                if should_retry
                                else None
                            )
                            log_failure(
                                self.config,
                                number,
                                exc,
                                attempt=attempt,
                                retry_decision=(
                                    "scheduled"
                                    if should_retry
                                    else "exhausted"
                                    if temporary and self.config.ai_max_retries
                                    else "none"
                                ),
                                temporary=temporary,
                                retries=self.config.ai_max_retries,
                                retry_delay_seconds=delay,
                            )
                            chunk_error = exc
                        finally:
                            response_info.reset(token)
                        if should_retry:
                            time.sleep(delay or 0)
                            continue
                        if result is None and isinstance(
                            chunk_error,
                            (
                                ConfigurationError,
                                ProviderInvalidRequest,
                                ProviderQuotaExceeded,
                            ),
                        ):
                            break
                        if result is None:
                            break
                        if result is not None:
                            break
                    if result is not None:
                        record.result = merge(record.result, result)
                        record.completed_chunks += 1
                    else:
                        record.failed_chunks.append(number)
                        if chunk_error is None:
                            chunk_error = last_error
                        last_error = chunk_error
                        record.warnings.append(
                            f"Chunk {number} (pages {min(chunk)}–{max(chunk)}): "
                            f"{last_error.code}. {last_error.public_message}"
                        )
                        if isinstance(
                            last_error,
                            (
                                ConfigurationError,
                                ProviderQuotaExceeded,
                            ),
                        ):
                            break
                if last_error:
                    if not record.completed_chunks:
                        raise last_error
                    record.status = "partial"
                    record.error = (
                        "Incomplete coverage. See chunk progress and warnings."
                    )
                else:
                    record.status = "completed"
            except ApplicationError as exc:
                record.status = "failed"
                record.error = exc.public_message
                raise
            except Exception:
                record.status = "failed"
                record.error = "Analysis could not be completed."
                raise
            finally:
                record.updated_at = datetime.now(UTC)
                self.results.put(record)
            return record
