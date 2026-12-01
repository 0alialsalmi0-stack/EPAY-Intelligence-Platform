
from datetime import date, datetime
from enum import Enum
from typing import Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


class AcquisitionJobStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class AcquisitionJobCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    module: str = Field(
        min_length=2,
        max_length=50,
    )

    source_id: str = Field(
        min_length=2,
        max_length=100,
        pattern=r"^[a-z0-9_]+$",
    )

    start_date: date
    end_date: date

    bbox: list[float] = Field(
        min_length=4,
        max_length=4,
    )

    cloud_cover_max: Optional[float] = Field(
        default=None,
        ge=0,
        le=100,
    )

    max_items: int = Field(
        default=100,
        ge=1,
        le=500,
    )

    target_crs: str = Field(
        default="EPSG:4326",
        min_length=4,
        max_length=30,
    )

    metadata_only: bool = False

    purpose: str = Field(
        min_length=5,
        max_length=500,
    )

    @model_validator(mode="after")
    def validate_request(self):
        if self.end_date < self.start_date:
            raise ValueError(
                "end_date must be on or after start_date."
            )

        west, south, east, north = self.bbox

        if not (-180 <= west <= 180):
            raise ValueError("Invalid western longitude.")

        if not (-180 <= east <= 180):
            raise ValueError("Invalid eastern longitude.")

        if not (-90 <= south <= 90):
            raise ValueError("Invalid southern latitude.")

        if not (-90 <= north <= 90):
            raise ValueError("Invalid northern latitude.")

        if west >= east:
            raise ValueError(
                "Western longitude must be less than eastern longitude."
            )

        if south >= north:
            raise ValueError(
                "Southern latitude must be less than northern latitude."
            )

        return self


class AcquisitionJobRecord(AcquisitionJobCreate):
    model_config = ConfigDict(
        extra="forbid",
        from_attributes=True,
    )

    job_id: str
    status: AcquisitionJobStatus
    result_count: int = Field(ge=0)
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime

class AcquisitionJobStatusUpdate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
    )

    status: AcquisitionJobStatus

    result_count: Optional[int] = Field(
        default=None,
        ge=0,
    )

    error_message: Optional[str] = Field(
        default=None,
        max_length=2000,
    )

    @model_validator(mode="after")
    def validate_status_update(self):
        if self.status == AcquisitionJobStatus.QUEUED:
            raise ValueError(
                "An acquisition job cannot be reset to queued."
            )

        if self.status == AcquisitionJobStatus.RUNNING:
            if self.result_count is not None:
                raise ValueError(
                    "result_count is only allowed for completed jobs."
                )

            if self.error_message is not None:
                raise ValueError(
                    "error_message is only allowed for failed jobs."
                )

        elif self.status == AcquisitionJobStatus.SUCCEEDED:
            if self.result_count is None:
                raise ValueError(
                    "result_count is required for succeeded jobs."
                )

            if self.error_message is not None:
                raise ValueError(
                    "A succeeded job cannot have an error_message."
                )

        elif self.status == AcquisitionJobStatus.FAILED:
            if (
                not self.error_message
                or not self.error_message.strip()
            ):
                raise ValueError(
                    "A non-empty error_message is required for failed jobs."
                )

        return self
