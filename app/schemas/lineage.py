
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


class ProcessingStatus(str, Enum):
    PLANNED = "planned"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class ProcessingRunRecord(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        from_attributes=True,
    )

    run_id: Optional[str] = None

    module: str = Field(min_length=2, max_length=100)
    operation: str = Field(min_length=2, max_length=255)
    algorithm_name: str = Field(min_length=2, max_length=255)
    algorithm_version: str = Field(min_length=1, max_length=100)

    input_evidence_ids: list[str] = Field(default_factory=list)
    output_evidence_ids: list[str] = Field(default_factory=list)

    parameters: dict = Field(default_factory=dict)
    execution_status: ProcessingStatus = ProcessingStatus.PLANNED

    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    failure_reason: Optional[str] = Field(
        default=None,
        max_length=2000,
    )

    limitations: list[str] = Field(default_factory=list)

    @field_validator(
        "input_evidence_ids",
        "output_evidence_ids",
    )
    @classmethod
    def validate_evidence_ids(cls, values):
        cleaned = [value.strip() for value in values]

        if any(not value for value in cleaned):
            raise ValueError(
                "Evidence IDs must not be empty."
            )

        if len(cleaned) != len(set(cleaned)):
            raise ValueError(
                "Evidence IDs must not contain duplicates."
            )

        return cleaned

    @model_validator(mode="after")
    def validate_processing_record(self):
        if (
            not self.input_evidence_ids
            and not self.output_evidence_ids
        ):
            raise ValueError(
                "At least one input or output evidence ID is required."
            )

        if (
            self.completed_at is not None
            and self.started_at is None
        ):
            raise ValueError(
                "started_at is required when completed_at is provided."
            )

        timestamps = [
            value
            for value in (self.started_at, self.completed_at)
            if value is not None
        ]

        for timestamp in timestamps:
            if (
                timestamp.tzinfo is None
                or timestamp.utcoffset() is None
            ):
                raise ValueError(
                    "Processing timestamps must include a timezone."
                )

        if (
            self.started_at is not None
            and self.completed_at is not None
            and self.completed_at < self.started_at
        ):
            raise ValueError(
                "completed_at must be on or after started_at."
            )

        if (
            self.execution_status == ProcessingStatus.RUNNING
            and self.started_at is None
        ):
            raise ValueError(
                "started_at is required for a running process."
            )

        if self.execution_status == ProcessingStatus.SUCCEEDED:
            if (
                self.started_at is None
                or self.completed_at is None
            ):
                raise ValueError(
                    "started_at and completed_at are required "
                    "for a succeeded process."
                )

        if self.execution_status == ProcessingStatus.FAILED:
            if (
                self.started_at is None
                or self.completed_at is None
            ):
                raise ValueError(
                    "started_at and completed_at are required "
                    "for a failed process."
                )

            if (
                not self.failure_reason
                or not self.failure_reason.strip()
            ):
                raise ValueError(
                    "failure_reason is required for a failed process."
                )

        return self

class ProcessingRunStatusUpdate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
    )

    execution_status: ProcessingStatus

    failure_reason: Optional[str] = Field(
        default=None,
        max_length=2000,
    )

    @model_validator(mode="after")
    def validate_status_update(self):
        if self.execution_status == ProcessingStatus.PLANNED:
            raise ValueError(
                "A processing run cannot be reset to planned."
            )

        if self.execution_status == ProcessingStatus.FAILED:
            if (
                not self.failure_reason
                or not self.failure_reason.strip()
            ):
                raise ValueError(
                    "failure_reason is required for failed status."
                )

        elif self.failure_reason is not None:
            raise ValueError(
                "failure_reason is only allowed for failed status."
            )

        return self
