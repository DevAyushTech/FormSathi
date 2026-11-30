import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import root
from app.api.v1 import router as v1
from app.config import settings
from app.core.exceptions import register_handlers
from app.core.security import configure_cors
from app.logging_config import configure_logging

logger = logging.getLogger("formsaathi.lifecycle")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    configure_logging(settings.log_level)
    logger.info("Application started")
    if settings.debug:
        logger.debug("Debug diagnostics enabled")
    try:
        yield
    finally:
        logger.info("Application stopped")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Government benefits and application navigator API.",
    lifespan=lifespan,
)
register_handlers(app)
cors_origins = list(dict.fromkeys([*settings.cors_origins, "https://form-sathi-khaki.vercel.app"]))
configure_cors(app, cors_origins)
app.include_router(root.router)
app.include_router(v1.router, prefix=settings.api_prefix)
