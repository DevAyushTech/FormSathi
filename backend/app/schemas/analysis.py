from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    PositiveInt,
    StringConstraints,
    ValidationInfo,
    model_validator,
)


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)


Excerpt = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1600)
]


class EvidenceSource(StrictModel):
    source_document_id: UUID
    page_number: PositiveInt
    text: Excerpt
    confidence: float = Field(ge=0, le=1)
    verification_required: bool


class Evidence(EvidenceSource):
    additional_evidence: list[EvidenceSource] = Field(default_factory=list)

    @model_validator(mode="before")
    @classmethod
    def bind_source(cls, data: object, info: ValidationInfo) -> object:
        # Only the single-document provider parsing path sets this context.
        # Keep any supplied ID intact so verify() rejects a contradiction.
        if (
            isinstance(data, dict)
            and "source_document_id" not in data
            and info.context
            and "source_id" in info.context
        ):
            return {**data, "source_document_id": str(info.context["source_id"])}
        return data


class Fact(StrictModel):
    value: Excerpt
    status: Literal["explicit", "inferred", "ambiguous", "conflicting"]
    evidence: Evidence


# Lists preserve multiple conditions and competing statements. Null means not found.
Facts = Annotated[list[Fact], Field(min_length=1)] | None


class Identification(StrictModel):
    scheme_name: Facts = None
    alternative_names: Facts = None
    ministry_department: Facts = None
    description: Facts = None
    scheme_type: Facts = None
    official_website: Facts = None
    application_portal: Facts = None
    notification_number: Facts = None


class Eligibility(StrictModel):
    minimum_age: Facts = None
    maximum_age: Facts = None
    annual_family_income_limit: Facts = None
    income_unit: Facts = None
    currency: Facts = None
    domicile: Facts = None
    education: Facts = None
    course: Facts = None
    institution: Facts = None
    academic_marks: Facts = None
    category: Facts = None
    gender: Facts = None
    disability: Facts = None
    employment: Facts = None
    other_conditions: Facts = None
    exceptions: Facts = None
    renewal_conditions: Facts = None


class RequiredDocument(StrictModel):
    name: Annotated[list[Fact], Field(min_length=1, max_length=10)]
    mandatory_or_optional: Facts = None
    conditions_format: Facts = None
    validity: Facts = None
    issuing_authority: Facts = None
    instructions: Facts = None


class Application(StrictModel):
    method: Facts = None
    portal: Facts = None
    process: Facts = None
    important_dates: Facts = None
    deadline: Facts = None
    renewal_deadline: Facts = None
    verification: Facts = None
    selection: Facts = None
    disbursement: Facts = None
    contact: Facts = None
    helpdesk: Facts = None


class Extraction(StrictModel):
    # Compatible models may omit empty sections. Missing data remains unknown.
    identification: Identification = Field(default_factory=Identification)
    eligibility: Eligibility = Field(default_factory=Eligibility)
    required_documents: Annotated[list[RequiredDocument], Field(min_length=1)] | None = None
    application: Application = Field(default_factory=Application)
    other_information: Facts = None


class AnalysisRecord(StrictModel):
    document_id: UUID
    version: Literal[1] = 1
    status: Literal["processing", "completed", "partial", "failed"]
    provider: str
    model: str
    created_at: datetime
    updated_at: datetime
    warnings: list[str] = Field(default_factory=list)
    error: str | None = None
    result: Extraction | None = None
    current_chunk: int = 0
    total_chunks: int = 0
    completed_chunks: int = 0
    failed_chunks: list[int] = Field(default_factory=list)
