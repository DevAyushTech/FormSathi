from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends

from app.schemas.analysis import AnalysisRecord
from app.services.ai_provider import CompatibleAI
from app.services.analysis import AnalysisService
from app.services.documents import DocumentService, document_service


router = APIRouter(prefix="/documents", tags=["Document intelligence"])


def analysis_service(
    docs: Annotated[DocumentService, Depends(document_service)],
) -> AnalysisService:
    return AnalysisService(docs.config, docs.repository, CompatibleAI(docs.config))


Service = Annotated[AnalysisService, Depends(analysis_service)]


@router.post("/{document_id}/analyze")
def analyze(document_id: UUID, service: Service) -> AnalysisRecord:
    return service.analyze(document_id)


@router.get("/{document_id}/analysis")
def analysis(document_id: UUID, service: Service) -> AnalysisRecord:
    return service.get(document_id)
