"""Private local files; each JSON revision becomes visible in one atomic replace."""

import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Protocol
from uuid import UUID

from pydantic import ValidationError

from app.core.document_errors import MissingDocument, PersistenceError
from app.schemas.documents import DocumentContent


class DocumentStorage(Protocol):
    def save(self, key: UUID, data: bytes) -> None: ...
    def retrieve(self, key: UUID) -> bytes: ...
    def exists(self, key: UUID) -> bool: ...
    def delete(self, key: UUID) -> None: ...


class DocumentRepository(Protocol):
    def put(self, record: DocumentContent) -> None: ...
    def get(self, key: UUID) -> DocumentContent: ...
    def delete(self, key: UUID) -> None: ...


class LocalFiles:
    def __init__(self, directory: Path, suffix: str = ".bin"):
        self.directory = directory.absolute()
        self.suffix = suffix

    def _path(self, key: UUID) -> Path:
        if not isinstance(key, UUID):
            raise ValueError("Expected a UUID")
        path = self.directory / (key.hex + self.suffix)
        if path.resolve() != path:
            raise PersistenceError()
        return path

    def save(self, key: UUID, data: bytes) -> None:
        tmp = None
        try:
            path = self._path(key)
            path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            with NamedTemporaryFile(dir=path.parent, delete=False) as out:
                tmp = Path(out.name)
                out.write(data)
            os.replace(tmp, path)
        except OSError as exc:
            raise PersistenceError() from exc
        finally:
            if tmp is not None:
                tmp.unlink(missing_ok=True)

    def retrieve(self, key: UUID) -> bytes:
        try:
            return self._path(key).read_bytes()
        except FileNotFoundError as exc:
            raise MissingDocument() from exc
        except OSError as exc:
            raise PersistenceError() from exc

    def exists(self, key: UUID) -> bool:
        try:
            return self._path(key).is_file()
        except OSError as exc:
            raise PersistenceError() from exc

    def delete(self, key: UUID) -> None:
        try:
            self._path(key).unlink(missing_ok=True)
        except OSError as exc:
            raise PersistenceError() from exc


class JsonRepository:
    def __init__(self, directory: Path):
        self.files = LocalFiles(directory, ".json")

    def put(self, record: DocumentContent) -> None:
        self.files.save(record.metadata.document_id, record.model_dump_json().encode())

    def get(self, key: UUID) -> DocumentContent:
        try:
            return DocumentContent.model_validate_json(self.files.retrieve(key))
        except ValidationError as exc:
            raise PersistenceError() from exc

    def delete(self, key: UUID) -> None:
        self.files.delete(key)
