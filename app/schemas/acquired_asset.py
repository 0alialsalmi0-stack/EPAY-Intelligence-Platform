
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


class AcquiredAssetStatus(str, Enum):
    DISCOVERED = "discovered"
    QUEUED = "queued"
    DOWNLOADING = "downloading"
    DOWNLOADED = "downloaded"
    FAILED = "failed"
    SKIPPED = "skipped"


class AcquiredAssetCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    provider_id: str = Field(min_length=2, max_length=100)
    source_id: str = Field(min_length=2, max_length=100)
    item_id: str = Field(min_length=1, max_length=255)
    asset_key: str = Field(min_length=1, max_length=100)
    remote_url: str = Field(min_length=8, max_length=2000)
    media_type: Optional[str] = Field(default=None, max_length=255)

    @model_validator(mode="after")
    def validate_remote_url(self):
        from urllib.parse import urlparse

        parsed = urlparse(self.remote_url)

        if parsed.scheme != "https" or not parsed.netloc:
            raise ValueError(
                "remote_url must be a valid HTTPS URL."
            )

        return self


class AcquiredAssetRecord(AcquiredAssetCreate):
    model_config = ConfigDict(
        extra="forbid",
        from_attributes=True,
    )

    asset_id: str
    job_id: str
    status: AcquiredAssetStatus
    storage_uri: Optional[str] = None
    byte_size: Optional[int] = Field(default=None, ge=0)
    checksum_sha256: Optional[str] = None
    error_message: Optional[str] = None
    discovered_at: datetime
    download_started_at: Optional[datetime] = None
    downloaded_at: Optional[datetime] = None


class AcquiredAssetStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: AcquiredAssetStatus
    storage_uri: Optional[str] = Field(default=None, max_length=2000)
    byte_size: Optional[int] = Field(default=None, ge=0)
    checksum_sha256: Optional[str] = Field(
        default=None,
        pattern=r"^[a-fA-F0-9]{64}$",
    )
    error_message: Optional[str] = Field(
        default=None,
        max_length=2000,
    )

    @model_validator(mode="after")
    def validate_status_fields(self):
        if self.status == AcquiredAssetStatus.DOWNLOADED:
            if not self.storage_uri:
                raise ValueError(
                    "storage_uri is required for downloaded assets."
                )

            if self.byte_size is None:
                raise ValueError(
                    "byte_size is required for downloaded assets."
                )

        if self.status == AcquiredAssetStatus.FAILED:
            if not self.error_message or not self.error_message.strip():
                raise ValueError(
                    "A non-empty error_message is required for failed assets."
                )

        if self.status != AcquiredAssetStatus.DOWNLOADED:
            if any(
                value is not None
                for value in (
                    self.storage_uri,
                    self.byte_size,
                    self.checksum_sha256,
                )
            ):
                raise ValueError(
                    "Download metadata is only allowed for downloaded assets."
                )

        if self.status != AcquiredAssetStatus.FAILED:
            if self.error_message is not None:
                raise ValueError(
                    "error_message is only allowed for failed assets."
                )

        return self
