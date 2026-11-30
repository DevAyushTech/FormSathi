import logging
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, Response, UploadFile
from fastapi.routing import APIRoute

from app.config import settings
from app.core.document_errors import DocumentTooLarge
from app.services.documents import DocumentService, document_service


logger = logging.getLogger("formsathi.upload")


class BoundedMultipartRoute(APIRoute):
    """Bound request body before multipart parsing."""

    def get_route_handler(self):
        handle = super().get_route_handler()

        async def bounded(request: Request):
            if request.method != "POST":
                return await handle(request)
            remaining = settings.max_upload_size_bytes + 65536

            async def receive():
                nonlocal remaining
                message = await request.receive()
                remaining -= len(message.get("body", b""))
                if remaining < 0:
                    raise HTTPException(413, detail="Upload too large")
                return message

            return await handle(Request(request.scope, receive))

        return bounded


router = APIRouter(
    prefix="/documents", tags=["Documents"], route_class=BoundedMultipartRoute
)
Service = Annotated[DocumentService, Depends(document_service)]


@router.post("/upload", status_code=201)
def upload(file: UploadFile, service: Service):
    logger.info(
        "Anonymous upload received: filename=%s size=%s", file.filename, file.size
    )
    limit = service.config.max_upload_size_bytes
    if file.size is not None and file.size > limit:
        raise DocumentTooLarge()
    data = file.file.read(limit + 1)
    if len(data) > limit:
        raise DocumentTooLarge()
    try:
        metadata = service.upload(data, file.filename or "", file.content_type)
        logger.info(
            "Anonymous document processed locally: document_id=%s status=%s",
            metadata.document_id,
            metadata.processing_status,
        )
        return metadata
    except Exception:
        logger.exception(
            "Document processing failed for filename=%s", file.filename
        )
        raise


@router.get("/{document_id}")
def metadata(document_id: UUID, service: Service):
    return service.repository.get(document_id).metadata


@router.get("/{document_id}/content")
def content(document_id: UUID, service: Service):
    return service.repository.get(document_id)


@router.delete("/{document_id}", status_code=204)
def delete(document_id: UUID, service: Service):
    service.delete(document_id)
    return Response(status_code=204)
