
from sqlalchemy.orm import Session

from app.models.acquisition import AcquisitionJob
from app.schemas.acquisition import AcquisitionJobCreate
from app.schemas.ingestion import DataAcquisitionRequest
from app.modules.ingestion import resolve_acquisition_source


def create_acquisition_job(
    db: Session,
    request: AcquisitionJobCreate,
) -> tuple[AcquisitionJob, dict]:
    """
    Validate and persist an acquisition job.

    This function creates a database record only.
    It does not download satellite data.
    """

    try:
        ingestion_request = DataAcquisitionRequest(
            **request.model_dump()
        )

        source_info = resolve_acquisition_source(
            ingestion_request
        )

    except ValueError as exc:
        raise ValueError(str(exc)) from exc

    job_data = request.model_dump()

    job_data["module"] = ingestion_request.module.value

    job = AcquisitionJob(
        **job_data,
        status="queued",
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
    query = db.query(AcquisitionJob)

    if module:
        query = query.filter(
            AcquisitionJob.module == module
        )

    return (
        query
        .order_by(AcquisitionJob.created_at.desc())
        .limit(limit)
        .all()
    )

