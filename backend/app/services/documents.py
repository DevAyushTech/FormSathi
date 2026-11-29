from datetime import UTC, datetime
from functools import lru_cache
from threading import Lock
from uuid import UUID, uuid4

from app.config import Settings, settings
from app.repositories.analysis import AnalysisRepository, analysis_lock
from app.repositories.documents import (
    DocumentRepository,
    DocumentStorage,
    JsonRepository,
    LocalFiles,
)
from app.schemas.documents import DocumentContent, DocumentMetadata, PageResult
from app.services.extraction import extract
from app.services.ocr import LocalOCR, OCRProvider
from app.utils.document_validation import validate

# MuPDF is not thread-safe. Serialize local ingestion; reads remain independent.
_writer = Lock()


class DocumentService:
    def __init__(
        self,
        config: Settings,
        storage: DocumentStorage,
        repository: DocumentRepository,
        ocr: OCRProvider,
    ):
        self.config = config
        self.storage = storage
        self.repository = repository
        self.ocr = ocr

    def upload(self, data: bytes, filename: str, mime: str | None) -> DocumentMetadata:
        with _writer:
            name, kind, count = validate(data, filename, mime, self.config)
            key = uuid4()
            record = DocumentContent(
                metadata=DocumentMetadata(
                    document_id=key,
                    original_filename=name,
                    file_type=kind,
                    file_size=len(data),
                    upload_timestamp=datetime.now(UTC),
                    page_count=count,
                )
            )
            meta = record.metadata
            self.storage.save(key, data)
            try:
                self.repository.put(record)
                meta.processing_status = "processing"
                self.repository.put(record)
                try:
                    record.pages.extend(extract(data, kind, self.config, self.ocr))
                except Exception:
                    for i in range(len(record.pages), count):
                        record.pages.append(
                            PageResult(
                                page_number=i + 1, warnings=["Extraction failed."]
                            )
                        )
                methods = {
                    p.extraction_method
                    for p in record.pages
                    if p.extracted_text.strip()
                }
                meta.extraction_method = (
                    methods.pop()
                    if len(methods) == 1
                    else ("mixed" if methods else "none")
                )
                meta.processing_status = (
                    "completed" if meta.extraction_method != "none" else "failed"
                )
                if meta.processing_status == "failed":
                    meta.error = "No readable text extracted. See page warnings."
                for page in record.pages:
                    meta.warnings.extend(
                        f"Page {page.page_number}: {w}" for w in page.warnings
                    )
                self.repository.put(record)
            except Exception:
                self.storage.delete(key)
                self.repository.delete(key)
                raise
            return meta

    def delete(self, key: UUID) -> None:
        with analysis_lock(key), _writer:
            self.repository.get(key)
            AnalysisRepository(self.config.document_storage_dir).delete(key)
            self.storage.delete(key)
            self.repository.delete(key)


@lru_cache
def document_service() -> DocumentService:
    root = settings.document_storage_dir
    return DocumentService(
        settings,
        LocalFiles(root / "originals"),
        JsonRepository(root / "records"),
        LocalOCR(settings),
    )
