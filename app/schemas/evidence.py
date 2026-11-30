
from datetime import date
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ValidationStatus(str, Enum):
    EXPLORATORY = "exploratory"
    ANALYTICALLY_PROCESSED = "analytically_processed"
    INDEPENDENTLY_VALIDATED = "independently_validated"
    FIELD_VALIDATED = "field_validated"


class EvidenceRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_name: str = Field(
        min_length=2,
        description="Name of the satellite, dataset, or source."
    )

    product_name: Optional[str] = None

    acquisition_date: Optional[date] = None

    spatial_resolution_m: Optional[float] = Field(
        default=None,
        gt=0
    )

    processing_method: Optional[str] = None

    processing_version: Optional[str] = None

    validation_status: ValidationStatus = (
        ValidationStatus.EXPLORATORY
    )

    confidence_score: Optional[float] = Field(
        default=None,
        ge=0,
        le=1,
        description="Evidence-based confidence score, not accuracy."
    )

    confidence_basis: Optional[str] = None

    limitations: list[str] = Field(default_factory=list)

    notes: Optional[str] = None
