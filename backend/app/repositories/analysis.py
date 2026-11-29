from pathlib import Path
from threading import Lock
from uuid import UUID

from pydantic import ValidationError

from app.core.analysis_errors import AnalysisMissing
from app.core.document_errors import MissingDocument, PersistenceError
from app.repositories.documents import LocalFiles
from app.schemas.analysis import AnalysisRecord

# Bound lock memory; coordinate deletes and analyses in the local single-worker backend.
_locks = tuple(Lock() for _ in range(64))


def analysis_lock(key: UUID):
    return _locks[key.int % len(_locks)]


class AnalysisRepository:
    def __init__(self, root: Path):
        self.files = LocalFiles(root / "analyses", ".json")

    def get(self, key: UUID) -> AnalysisRecord:
        try:
            return AnalysisRecord.model_validate_json(self.files.retrieve(key))
        except MissingDocument:
            raise AnalysisMissing() from None
        except ValidationError:
            raise PersistenceError() from None

    def put(self, record: AnalysisRecord) -> None:
        self.files.save(record.document_id, record.model_dump_json().encode())

    def delete(self, key: UUID) -> None:
        self.files.delete(key)
