
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.acquisition import (
    create_acquisition_job,
    get_acquisition_job,
    list_acquisition_jobs,
    update_acquisition_job_status,
)
from app.schemas.acquisition import (
    AcquisitionJobCreate,
    AcquisitionJobRecord,
    AcquisitionJobStatusUpdate,
)


router = APIRouter(
    prefix="/acquisition",
    tags=["Acquisition Jobs"],
)


@router.post(
    "/jobs",
    response_model=AcquisitionJobRecord,
    status_code=status.HTTP_201_CREATED,
)
def create_job(
    request: AcquisitionJobCreate,
    db: Session = Depends(get_db),
):
    try:
        job, _ = create_acquisition_job(db, request)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    return job


@router.get(
    "/jobs",
    response_model=list[AcquisitionJobRecord],
)
def list_jobs(
    module: str | None = Query(default=None, min_length=2),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return list_acquisition_jobs(
        db,
        module=module,
        limit=limit,
    )


@router.get(
    "/jobs/{job_id}",
    response_model=AcquisitionJobRecord,
)
def get_job(
    job_id: str,
    db: Session = Depends(get_db),
):
    job = get_acquisition_job(db, job_id)

    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Acquisition job not found.",
        )

    return job


@router.patch(
    "/jobs/{job_id}/status",
    response_model=AcquisitionJobRecord,
)
def update_job_status(
    job_id: str,
    update: AcquisitionJobStatusUpdate,
    db: Session = Depends(get_db),
):
    try:
        job = update_acquisition_job_status(
            db,
            job_id,
            update,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Acquisition job not found.",
        )

    return job
