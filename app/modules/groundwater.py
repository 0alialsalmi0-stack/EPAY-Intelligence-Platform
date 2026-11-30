
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class GroundwaterIndicator(str, Enum):
    GEOLOGY = "geology"
    TERRAIN = "terrain"
    DRAINAGE = "drainage"
    RAINFALL = "rainfall"
    VEGETATION = "vegetation"
    SOIL_MOISTURE = "soil_moisture"
    LAND_DEFORMATION = "land_deformation"
    GRAVITY_CHANGE = "gravity_change"


class AssessmentLevel(str, Enum):
    EXPLORATORY = "exploratory"
    ANALYTICAL = "analytical"
    INDEPENDENTLY_VALIDATED = "independently_validated"
    FIELD_VALIDATED = "field_validated"


class GroundwaterAssessment(BaseModel):
    area_name: str = Field(min_length=2)

    indicators: list[GroundwaterIndicator] = Field(
        default_factory=list
    )

    assessment_level: AssessmentLevel = (
        AssessmentLevel.EXPLORATORY
    )

    groundwater_potential: Optional[float] = Field(
        default=None,
        ge=0,
        le=1,
        description="Must be calculated from validated evidence."
    )

    well_location_confirmed: bool = False

    water_depth_m: Optional[float] = Field(
        default=None,
        gt=0,
        description="Requires an independent well measurement."
    )

    pumping_status: Optional[str] = None

    data_gaps: list[str] = Field(default_factory=list)

    limitations: list[str] = Field(default_factory=list)


def get_groundwater_module_info():
    return {
        "module": "EPAY Groundwater Intelligence",
        "version": "0.1.0",
        "status": "development",
        "initial_study_area": [
            "Sana'a Basin",
            "Sana'a Governorate",
            "Amanat Al Asimah"
        ],
        "capabilities": [
            "groundwater potential assessment",
            "well inventory and monitoring",
            "pumping and depletion indicators",
            "land deformation monitoring"
        ],
        "scientific_note": (
            "Satellite indicators alone cannot confirm "
            "well locations, groundwater depth, or yield."
        )
    }
