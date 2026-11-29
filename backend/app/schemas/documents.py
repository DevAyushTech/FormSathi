from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, PositiveInt

Method = Literal["pdf_text", "ocr", "none"]
Status = Literal["uploaded", "processing", "completed", "failed"]


class PageResult(BaseModel):
    page_number: PositiveInt
    extracted_text: str = ""
    extraction_method: Method = "none"
    requires_ocr: bool = False
    warnings: list[str] = Field(default_factory=list)
    width_px: PositiveInt | None = None
    height_px: PositiveInt | None = None


class DocumentMetadata(BaseModel):
    document_id: UUID
    original_filename: str
    file_type: Literal["pdf", "jpeg", "png"]
    file_size: PositiveInt
    upload_timestamp: datetime
    processing_status: Status = "uploaded"
    page_count: PositiveInt
    extraction_method: Literal["pdf_text", "ocr", "mixed", "none"] = "none"
    warnings: list[str] = Field(default_factory=list)
    error: str | None = None


class DocumentContent(BaseModel):
    metadata: DocumentMetadata
    pages: list[PageResult] = Field(default_factory=list)
