from app.core.exceptions import ApplicationError


class InvalidDocument(ApplicationError):
    status = 422
    code = "invalid_document"
    public_message = "Empty, damaged, encrypted, or unsupported document content."


class UnsupportedDocument(ApplicationError):
    status = 415
    code = "unsupported_document"
    public_message = (
        "Unsupported or inconsistent document extension, MIME type, or signature."
    )


class DocumentTooLarge(ApplicationError):
    status = 413
    code = "document_limit"
    public_message = "Document exceeds the configured size, image, or page limit."


class MissingDocument(ApplicationError):
    status = 404
    code = "document_not_found"
    public_message = "Document not found."


class PersistenceError(ApplicationError):
    status = 503
    code = "document_storage_error"
    public_message = "Document storage is unavailable."
