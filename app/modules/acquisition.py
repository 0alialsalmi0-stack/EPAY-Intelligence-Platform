
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.acquisition import AcquisitionJob
from app.schemas.acquisition import (
    AcquisitionJobCreate,
    AcquisitionJobStatus,
    AcquisitionJobStatusUpdate,
)
from app.schemas.ingestion import DataAcquisitionRequest
from app.modules.ingestion import resolve_acquisition_source


def create_acquisition_job(
    db: Session,
    request: AcquisitionJobCreate,
) -> tuple[AcquisitionJob, dict]:
    """
    Validate and persist an acquisition job.
    This function does not download satellite data.
    """

    ingestion_request = DataAcquisitionRequest(
        **request.model_dump()
    )

    source_info = resolve_acquisition_source(
        ingestion_request
    )

    job_data = request.model_dump()
    job_data["module"] = ingestion_request.module.value

    job = AcquisitionJob(
        **job_data,
        status=AcquisitionJobStatus.QUEUED.value,
        result_count=0,
    )

    try:
        db.add(job)
        db.commit()
        db.refresh(job)
    except Exception:
        db.rollback()
        raise

    return job, source_info


def get_acquisition_job(
    db: Session,
    job_id: str,
) -> AcquisitionJob | None:
    return db.get(AcquisitionJob, job_id)


def list_acquisition_jobs(
    db: Session,
    module: str | None = None,
    limit: int = 100,
) -> list[AcquisitionJob]:
    statement = select(AcquisitionJob)

    if module:
        statement = statement.where(
            AcquisitionJob.module == module
        )

    statement = statement.order_by(
        AcquisitionJob.created_at.desc()
    ).limit(limit)

    return list(db.scalars(statement).all())


def update_acquisition_job_status(
    db: Session,
    job_id: str,
    update: AcquisitionJobStatusUpdate,
) -> AcquisitionJob | None:
    job = db.get(AcquisitionJob, job_id)

    if job is None:
        return None

    current = AcquisitionJobStatus(job.status)
    target = update.status

    allowed_transitions = {
        AcquisitionJobStatus.QUEUED: {
            AcquisitionJobStatus.RUNNING,
        },
        AcquisitionJobStatus.RUNNING: {
            AcquisitionJobStatus.SUCCEEDED,
            AcquisitionJobStatus.FAILED,
        },
        AcquisitionJobStatus.SUCCEEDED: set(),
        AcquisitionJobStatus.FAILED: set(),
    }

    if target not in allowed_transitions[current]:
        raise ValueError(
            f"Invalid acquisition transition: "
            f"{current.value} -> {target.value}"
        )

    now = datetime.now(timezone.utc)

    if target == AcquisitionJobStatus.RUNNING:
        job.started_at = now

    elif target == AcquisitionJobStatus.SUCCEEDED:
        job.completed_at = now
        job.result_count = update.result_count

    elif target == AcquisitionJobStatus.FAILED:
        job.completed_at = now
        job.error_message = update.error_message

    job.status = target.value

    try:
        db.commit()
        db.refresh(job)
    except Exception:
        db.rollback()
        raise

    return job
