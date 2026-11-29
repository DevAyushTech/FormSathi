from fastapi import APIRouter

from app.api.v1.endpoints import analysis, chat, documents, health

router = APIRouter()
router.include_router(health.router)
router.include_router(chat.router)
router.include_router(documents.router)
router.include_router(analysis.router)
