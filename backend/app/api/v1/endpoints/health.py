from fastapi import APIRouter

from app.config import settings
from app.schemas.common import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health() -> HealthResponse:
    return HealthResponse(
        status="healthy", application=settings.app_name, version=settings.app_version
    )
