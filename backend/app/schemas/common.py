from typing import Literal

from pydantic import BaseModel


class WelcomeResponse(BaseModel):
    message: str
    version: str


class HealthResponse(BaseModel):
    status: Literal["healthy"]
    application: str
    version: str


class ErrorResponse(BaseModel):
    code: str
    message: str
