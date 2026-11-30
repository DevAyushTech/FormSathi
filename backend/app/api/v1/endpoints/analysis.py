from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from app.config import settings
from app.core.auth import OptionalUser
from app.core.user_data import db_request
from app.schemas.analysis import AnalysisRecord
from app.schemas.documents import DocumentContent
from app.services.ai_provider import CompatibleAI
from app.services.analysis import AnalysisService
from app.services.documents import DocumentService, document_service

router=APIRouter(prefix="/documents",tags=["Document intelligence"])

def analysis_service(docs:Annotated[DocumentService,Depends(document_service)])->AnalysisService:
    return AnalysisService(docs.config,docs.repository,CompatibleAI(docs.config))
Service=Annotated[AnalysisService,Depends(analysis_service)]

def load_owned_doc(user,service,key):
    rows=db_request(user,"documents","GET",f"id=eq.{key}&select=document_payload")
    if not rows: raise HTTPException(404,detail="Document not found.")
    payload=rows[0].get("document_payload")
    if not payload: raise HTTPException(409,detail="Document payload unavailable.")
    doc=DocumentContent.model_validate(payload)
    service.documents.put(doc)
    return doc

@router.post("/{document_id}/analyze")
def analyze(document_id:UUID,service:Service,user:OptionalUser):
    if settings.environment == "test" or user is None:
        return service.analyze(document_id)
    load_owned_doc(user,service,document_id)
    record=service.analyze(document_id)
    db_request(user,"document_analyses","POST","",{
      "document_id":str(document_id),"owner_id":user.user_id,"status":record.status,
      "provider":record.provider,"model":record.model,"result":record.result.model_dump(mode="json") if record.result else None,
      "warnings":record.warnings,"error_message":record.error
    })
    return record

@router.get("/{document_id}/analysis")
def analysis(document_id:UUID,service:Service,user:OptionalUser):
    if settings.environment == "test" or user is None:
        return service.get(document_id)
    load_owned_doc(user,service,document_id)
    rows=db_request(user,"document_analyses","GET",f"document_id=eq.{document_id}&select=*&order=created_at.desc&limit=1")
    if not rows:
        raise HTTPException(404,detail="Analysis not found.")
    row=rows[0]
    return {
      "document_id":str(document_id),"status":row["status"],"provider":row.get("provider") or "",
      "model":row.get("model") or "","result":row.get("result"),
      "warnings":row.get("warnings") or [],"error":row.get("error_message"),
      "created_at":row["created_at"],"updated_at":row["updated_at"]
    }
