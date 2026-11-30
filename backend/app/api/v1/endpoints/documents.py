from typing import Annotated
import logging
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Request, Response, UploadFile
from fastapi.routing import APIRoute
from app.config import settings
from app.core.auth import OptionalUser
from app.core.document_errors import DocumentTooLarge
from app.core.user_data import db_request, storage_upload, storage_delete
from app.schemas.documents import DocumentContent, DocumentMetadata
from app.services.documents import DocumentService, document_service

logger=logging.getLogger('formsathi.upload')

class BoundedMultipartRoute(APIRoute):
    """Bound request body before multipart parsing."""
    def get_route_handler(self):
        handle=super().get_route_handler()
        async def bounded(request: Request):
            if request.method!="POST": return await handle(request)
            remaining=settings.max_upload_size_bytes+65536
            async def receive():
                nonlocal remaining
                message=await request.receive()
                remaining-=len(message.get("body",b""))
                if remaining<0: raise HTTPException(413,detail="Upload too large")
                return message
            return await handle(Request(request.scope,receive))
        return bounded

router=APIRouter(prefix="/documents",tags=["Documents"],route_class=BoundedMultipartRoute)
Service=Annotated[DocumentService,Depends(document_service)]

def _owned(user,document_id:UUID):
    rows=db_request(user,"documents","GET",f"id=eq.{document_id}&select=*")
    if not rows: raise HTTPException(status_code=404,detail="Document not found.")
    row=rows[0]
    if row.get("owner_id")!=user.user_id: raise HTTPException(status_code=404,detail="Document not found.")
    return row

@router.post("/upload",status_code=201)
def upload(file:UploadFile,service:Service,user:OptionalUser):
    logger.info('Upload request received: user=%s filename=%s content_type=%s size=%s',user.user_id,file.filename,file.content_type,file.size)
    limit=service.config.max_upload_size_bytes
    if file.size is not None and file.size>limit: raise DocumentTooLarge()
    data=file.file.read(limit+1)
    if len(data)>limit: raise DocumentTooLarge()
    try:
        metadata=service.upload(data,file.filename or "",file.content_type)
        logger.info('Local document processing completed: document_id=%s status=%s',metadata.document_id,metadata.processing_status)
    except Exception:
        logger.exception('Local document processing failed for filename=%s',file.filename)
        raise
    if settings.environment == "test" or user is None:
        logger.info('Anonymous prototype upload stored in instance-local document repository: document_id=%s',metadata.document_id)
        return metadata
    record=service.repository.get(metadata.document_id)
    path=f"{user.user_id}/{metadata.document_id}/{metadata.original_filename}"
    uploaded_to_storage=False
    try:
        logger.info('Uploading to Supabase Storage: path=%s bytes=%s',path,len(data))
        storage_upload(user,path,data,file.content_type or "application/octet-stream")
        uploaded_to_storage=True
        logger.info('Supabase Storage upload succeeded: document_id=%s',metadata.document_id)
        payload=record.model_dump(mode="json")
        logger.info('Saving document metadata to Supabase: document_id=%s',metadata.document_id)
        db_request(user,"documents","POST","",{
            "id":str(metadata.document_id),"owner_id":user.user_id,
            "original_filename":metadata.original_filename,"mime_type":file.content_type or "application/octet-stream",
            "file_size":metadata.file_size,"storage_path":path,
            "processing_status":metadata.processing_status,
            "extracted_text":"\n".join(p.extracted_text for p in record.pages),
            
            "document_payload":payload
        })
    except Exception:
        logger.exception('Document persistence failed: document_id=%s storage_uploaded=%s',metadata.document_id,uploaded_to_storage)
        if uploaded_to_storage:
            try: storage_delete(user,path)
            except Exception: pass
        service.delete(metadata.document_id)
        raise
    return metadata

@router.get("/{document_id}")
def metadata(document_id:UUID,user:OptionalUser,service:Service):
    if settings.environment == "test" or user is None: return service.repository.get(document_id).metadata
    row=_owned(user,document_id)
    payload=row.get("document_payload") or {}; return payload.get("metadata",{})

@router.get("/{document_id}/content")
def content(document_id:UUID,user:OptionalUser,service:Service):
    if settings.environment == "test" or user is None: return service.repository.get(document_id)
    row=_owned(user,document_id)
    return row.get("document_payload")

@router.delete("/{document_id}",status_code=204)
def delete(document_id:UUID,service:Service,user:OptionalUser):
    if settings.environment == "test" or user is None:
        service.delete(document_id)
        return Response(status_code=204)
    row=_owned(user,document_id)
    try: storage_delete(user,row["storage_path"])
    except Exception: raise
    db_request(user,"documents","DELETE",f"id=eq.{document_id}")
    try:
        service.delete(document_id)
    except Exception:
        # Render instances may not have the temporary processing cache for this upload.
        pass
    return Response(status_code=204)
