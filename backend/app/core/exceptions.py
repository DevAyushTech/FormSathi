import logging
from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.schemas.common import ErrorResponse

logger = logging.getLogger("formsaathi.errors")


class ApplicationError(Exception):
    """Base for expected failures; never serialize the exception text."""

    status = 500
    code = "application_error"
    public_message = "The request could not be completed."


def register_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApplicationError)
    async def application_error(
        request: Request, exc: ApplicationError
    ) -> JSONResponse:
        return error(exc.status, exc.code, exc.public_message)

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException) -> JSONResponse:
        status = HTTPStatus._value2member_map_.get(exc.status_code)
        return error(
            exc.status_code,
            "http_error",
            status.phrase if status else "Request failed",
            exc.headers,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        return error(422, "validation_error", "Invalid request.")

    # Catch inside Starlette's server-error middleware so Uvicorn doesn't re-log
    # the raw exception (which can contain user input).
    @app.middleware("http")
    async def unexpected_errors(request: Request, call_next):
        try:
            return await call_next(request)
        except Exception:
            logger.error("Unexpected request failure")
            return error(500, "internal_error", "Internal server error.")


def error(status: int, code: str, message: str, headers=None) -> JSONResponse:
    return JSONResponse(
        ErrorResponse(code=code, message=message).model_dump(),
        status_code=status,
        headers=headers,
    )
