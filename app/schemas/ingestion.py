
from datetime import date
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


class AcquisitionModule(str, Enum):
    GROUNDWATER = "groundwater"
    AGRICULTURE = "agriculture"
    IRRIGATION = "irrigation"
    HAZARDS = "hazards"


class DataAcquisitionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    module: AcquisitionModule

    source_id: str = Field(
        min_length=2,
        max_length=100,
        pattern=r"^[a-z0-9_]+$",
    )

    start_date: date
    end_date: date

    # WGS84 bounding box:
    # [west longitude, south latitude, east longitude, north latitude]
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
    def validate_acquisition_request(self):
        if self.end_date < self.start_date:
            raise ValueError(
                "end_date must be on or after start_date."
            )

        west, south, east, north = self.bbox

        if not all(
            -180 <= value <= 180
            for value in (west, east)
        ):
            raise ValueError(
                "Longitude values must be between -180 and 180."
            )

        if not all(
            -90 <= value <= 90
            for value in (south, north)
        ):
            raise ValueError(
                "Latitude values must be between -90 and 90."
            )

        if west >= east:
            raise ValueError(
                "The western longitude must be less than the eastern longitude."
            )

        if south >= north:
            raise ValueError(
                "The southern latitude must be less than the northern latitude."
            )

        return self
