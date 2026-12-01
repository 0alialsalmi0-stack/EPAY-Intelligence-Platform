
from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ProviderSearchRequestSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_id: str = Field(
        min_length=2,
        max_length=100,
        pattern=r"^[a-z0-9_]+$",
    )

    start_date: date
    end_date: date

    # WGS84 order: west, south, east, north
    bbox: list[float] = Field(
        min_length=4,
        max_length=4,
    )

    cloud_cover_max: float | None = Field(
        default=None,
        ge=0,
        le=100,
    )

    max_items: int = Field(
        default=100,
        ge=1,
        le=500,
    )

    @model_validator(mode="after")
    def validate_search_request(self):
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

        if west >= east or south >= north:
            raise ValueError("Invalid bounding box order.")

        return self


class ProviderSearchItemSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    item_id: str
    source_id: str
    acquired_at: datetime
    bbox: list[float] | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    assets: dict[str, str] = Field(default_factory=dict)


class ProviderSearchResponseSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    provider_id: str
    items: list[ProviderSearchItemSchema]
    next_page_token: str | None = None
    warnings: list[str] = Field(default_factory=list)
