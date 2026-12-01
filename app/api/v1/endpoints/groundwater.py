
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.groundwater import GroundwaterAssessmentRecord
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
    db: Session = Depends(get_db),
):
    payload = assessment.model_dump(mode="json")

    record = GroundwaterAssessmentRecord(**payload)

    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "status": "saved",
        "module": "EPAY Groundwater Intelligence",
        "message": (
            "Assessment saved successfully. "
            "No groundwater prediction has been calculated."
        ),
        "assessment_id": record.assessment_id,
        "created_at": record.created_at.isoformat(),
        "assessment": payload,
    }
