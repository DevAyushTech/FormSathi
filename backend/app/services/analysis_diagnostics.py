"""Request-local diagnostic metadata. Only bounded, non-content fields belong here."""

import logging
import re
from contextvars import ContextVar

from app.config import Settings
from app.core.exceptions import ApplicationError

response_info: ContextVar[dict | None] = ContextVar("analysis_response", default=None)


def note(**metadata) -> None:
    info = response_info.get()
    if info is not None:
        info.update(metadata)


def log_failure(
    config: Settings,
    chunk: int,
    exc: ApplicationError,
    attempt: int = 1,
    retry_decision: str = "none",
    temporary: bool = False,
    retries: int = 0,
    retry_delay_seconds: float | None = None,
) -> None:
    def label(value: str) -> str:
        if config.ai_api_key and config.ai_api_key.get_secret_value() in value:
            return "redacted"
        return value if re.fullmatch(r"[\w./:-]{1,96}", value, re.ASCII) else "other"

    info = response_info.get() or {}
    retry_attempt = (
        attempt if retry_decision == "scheduled" else min(max(0, attempt - 1), retries)
    )
    logging.getLogger("formsaathi.analysis").warning(
        "chunk_failure provider=%s model=%s chunk=%d attempt=%d reason=%s "
        "temporary=%s duration_ms=%s request_bytes=%s response_bytes=%s "
        "connect_timeout_seconds=%s response_timeout_seconds=%s "
        "http_status=%s retry=%s retry_progress=%d/%d retry_delay_seconds=%s "
        "detail=%s response=%s",
        label(config.ai_provider),
        label(config.ai_model),
        chunk,
        attempt,
        getattr(exc, "reason", exc.code),
        temporary,
        info.get("duration_ms"),
        info.get("request_bytes"),
        info.get("response_bytes"),
        info.get("connect_timeout_seconds"),
        info.get("response_timeout_seconds"),
        info.get("http_status"),
        retry_decision,
        retry_attempt,
        retries,
        retry_delay_seconds,
        getattr(exc, "detail", ""),
        info,
    )


def log_success(config: Settings, chunk: int, attempt: int, retries: int) -> None:
    def label(value: str) -> str:
        if config.ai_api_key and config.ai_api_key.get_secret_value() in value:
            return "redacted"
        return value if re.fullmatch(r"[\w./:-]{1,96}", value, re.ASCII) else "other"

    info = response_info.get() or {}
    logging.getLogger("formsaathi.analysis").info(
        "chunk_success provider=%s model=%s chunk=%d attempt=%d duration_ms=%s "
        "request_bytes=%s response_bytes=%s connect_timeout_seconds=%s "
        "response_timeout_seconds=%s http_status=%s retry=none retry_progress=%d/%d",
        label(config.ai_provider),
        label(config.ai_model),
        chunk,
        attempt,
        info.get("duration_ms"),
        info.get("request_bytes"),
        info.get("response_bytes"),
        info.get("connect_timeout_seconds"),
        info.get("response_timeout_seconds"),
        info.get("http_status"),
        max(0, attempt - 1),
        retries,
    )
