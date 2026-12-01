
from datetime import date
from enum import Enum
from typing import Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


class ValidationStatus(str, Enum):
    EXPLORATORY = "exploratory"
    ANALYTICALLY_PROCESSED = "analytically_processed"
    INDEPENDENTLY_VALIDATED = "independently_validated"
    FIELD_VALIDATED = "field_validated"


class DataStatus(str, Enum):
    PLANNED = "planned"
    AVAILABLE = "available"
    INGESTED = "ingested"
    PROCESSED = "processed"
    UNAVAILABLE = "unavailable"


class EvidenceRecord(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        from_attributes=True,
    )

    evidence_id: Optional[str] = None

    module: str = Field(
        min_length=2,
        description="EPAY module that uses this evidence.",
    )

    source_name: str = Field(
        min_length=2,
        description="Satellite, dataset, or evidence source.",
    )

    product_name: Optional[str] = None
    source_url: Optional[str] = None

    data_status: DataStatus = DataStatus.PLANNED

    acquisition_date: Optional[date] = None
    period_start: Optional[date] = None
    period_end: Optional[date] = None
    temporal_resolution: Optional[str] = None

    spatial_resolution_m: Optional[float] = Field(
        default=None,
        gt=0,
    )

    spatial_coverage: Optional[str] = None
    coordinate_reference_system: Optional[str] = None

    processing_method: Optional[str] = None
    processing_version: Optional[str] = None
    processing_parameters: dict = Field(default_factory=dict)

    quality_flags: list[str] = Field(default_factory=list)

    uncertainty_value: Optional[float] = Field(
        default=None,
        ge=0,
    )
    uncertainty_unit: Optional[str] = None
    uncertainty_description: Optional[str] = None

    validation_status: ValidationStatus = (
        ValidationStatus.EXPLORATORY
    )

    confidence_score: Optional[float] = Field(
        default=None,
        ge=0,
        le=1,
        description=(
            "Evidence-based confidence score, "
            "not a measured accuracy value."
        ),
    )

    confidence_basis: Optional[str] = None

    limitations: list[str] = Field(default_factory=list)
    lineage: list[str] = Field(default_factory=list)
    citations: list[str] = Field(default_factory=list)

    notes: Optional[str] = None

    @model_validator(mode="after")
    def validate_scientific_consistency(self):
        if (
            self.period_start is not None
            and self.period_end is not None
            and self.period_end < self.period_start
        ):
            raise ValueError(
                "period_end must be on or after period_start."
            )

        if self.confidence_score is not None:
            if not self.confidence_basis or not self.confidence_basis.strip():
                raise ValueError(
                    "confidence_basis is required when "
                    "confidence_score is provided."
                )

        return self
