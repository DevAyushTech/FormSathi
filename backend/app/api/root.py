from fastapi import APIRouter

from app.config import settings
from app.schemas.common import WelcomeResponse

router = APIRouter()


@router.get("/", tags=["General"])
async def welcome() -> WelcomeResponse:
    return WelcomeResponse(
        message=f"Welcome to {settings.app_name} API", version=settings.app_version
    )
