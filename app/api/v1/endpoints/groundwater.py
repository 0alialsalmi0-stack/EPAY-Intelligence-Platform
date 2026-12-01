
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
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


@router.get("/assessments")
def list_groundwater_assessments(
    area_name: str | None = Query(default=None, min_length=2),
    db: Session = Depends(get_db),
):
    statement = select(GroundwaterAssessmentRecord)

    if area_name:
        statement = statement.where(
            GroundwaterAssessmentRecord.area_name == area_name
        )

    statement = statement.order_by(
        GroundwaterAssessmentRecord.created_at.desc()
    )

    records = db.scalars(statement).all()

    return {
        "total": len(records),
        "assessments": [
            {
                "assessment_id": record.assessment_id,
                "area_name": record.area_name,
                "indicators": record.indicators,
                "assessment_level": record.assessment_level,
                "groundwater_potential": record.groundwater_potential,
                "well_location_confirmed": record.well_location_confirmed,
                "water_depth_m": record.water_depth_m,
                "pumping_status": record.pumping_status,
                "data_gaps": record.data_gaps,
                "limitations": record.limitations,
                "created_at": (
                    record.created_at.isoformat()
                    if record.created_at
                    else None
                ),
            }
            for record in records
        ],
    }


@router.get("/assessments/{assessment_id}")
def get_groundwater_assessment(
    assessment_id: str,
    db: Session = Depends(get_db),
):
    record = db.get(
        GroundwaterAssessmentRecord,
        assessment_id,
    )

    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Groundwater assessment not found",
        )

    return {
        "assessment_id": record.assessment_id,
        "area_name": record.area_name,
        "indicators": record.indicators,
        "assessment_level": record.assessment_level,
        "groundwater_potential": record.groundwater_potential,
        "well_location_confirmed": record.well_location_confirmed,
        "water_depth_m": record.water_depth_m,
        "pumping_status": record.pumping_status,
        "data_gaps": record.data_gaps,
        "limitations": record.limitations,
        "created_at": (
            record.created_at.isoformat()
            if record.created_at
            else None
        ),
    }
