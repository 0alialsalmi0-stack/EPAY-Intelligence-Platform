
from fastapi import APIRouter

from app.modules.groundwater import (
    GroundwaterAssessment,
    get_groundwater_module_info,
)

router = APIRouter(
    prefix="/groundwater",
    tags=["Groundwater Intelligence"],
)


@router.get("/")
def groundwater_status():
    return get_groundwater_module_info()


@router.post("/assess")
def submit_groundwater_assessment(
    assessment: GroundwaterAssessment,
):
    return {
        "status": "received",
        "module": "EPAY Groundwater Intelligence",
        "message": (
            "Assessment data received successfully. "
            "No groundwater prediction has been calculated."
        ),
        "assessment": assessment.model_dump(mode="json"),
    }
