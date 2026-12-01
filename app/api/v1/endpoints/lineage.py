
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.evidence import Evidence
from app.models.lineage import ProcessingRun
from app.schemas.lineage import (
    ProcessingRunRecord,
    ProcessingRunStatusUpdate,
    ProcessingStatus,
)


router = APIRouter(
    prefix="/lineage",
    tags=["Data Lineage"],
)


def _normalize_record_timestamps(record):
    for field in ("started_at", "completed_at"):
        value = getattr(record, field)

        if value is not None and value.tzinfo is None:
            setattr(
                record,
                field,
                value.replace(tzinfo=timezone.utc),
            )

    return record


def _validate_evidence_references(
    evidence_ids: list[str],
    db: Session,
) -> None:
    if not evidence_ids:
        return

    existing_ids = set(
        db.scalars(
            select(Evidence.evidence_id).where(
                Evidence.evidence_id.in_(set(evidence_ids))
            )
        ).all()
    )

    missing_ids = sorted(set(evidence_ids) - existing_ids)

    if missing_ids:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "message": "Referenced evidence records do not exist.",
                "missing_evidence_ids": missing_ids,
            },
        )


@router.post(
    "/runs",
    response_model=ProcessingRunRecord,
    status_code=status.HTTP_201_CREATED,
)
def create_processing_run(
    record: ProcessingRunRecord,
    db: Session = Depends(get_db),
):
    evidence_ids = (
        record.input_evidence_ids
        + record.output_evidence_ids
    )

    _validate_evidence_references(evidence_ids, db)

    data = record.model_dump(exclude={"run_id"})
    data["execution_status"] = record.execution_status.value

    db_record = ProcessingRun(
        run_id=record.run_id or str(uuid4()),
        **data,
    )

    db.add(db_record)
    db.commit()
    db.refresh(db_record)

    return _normalize_record_timestamps(db_record)


@router.patch(
    "/runs/{run_id}/status",
    response_model=ProcessingRunRecord,
)
def update_processing_run_status(
    run_id: str,
    update: ProcessingRunStatusUpdate,
    db: Session = Depends(get_db),
):
    record = db.get(ProcessingRun, run_id)

    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Processing run not found.",
        )

    current_status = ProcessingStatus(record.execution_status)
    new_status = update.execution_status

    if current_status in (
        ProcessingStatus.SUCCEEDED,
        ProcessingStatus.FAILED,
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A completed processing run cannot be changed.",
        )

    if (
        current_status == ProcessingStatus.PLANNED
        and new_status != ProcessingStatus.RUNNING
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A planned run must transition to running first.",
        )

    if (
        current_status == ProcessingStatus.RUNNING
        and new_status not in (
            ProcessingStatus.SUCCEEDED,
            ProcessingStatus.FAILED,
        )
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A running run can only succeed or fail.",
        )

    now = datetime.now(timezone.utc)

    if new_status == ProcessingStatus.RUNNING:
        record.started_at = now

    elif new_status in (
        ProcessingStatus.SUCCEEDED,
        ProcessingStatus.FAILED,
    ):
        record.completed_at = now

    record.execution_status = new_status.value
    record.failure_reason = update.failure_reason

    db.commit()
    db.refresh(record)

    return _normalize_record_timestamps(record)


@router.get(
    "/runs",
    response_model=list[ProcessingRunRecord],
)
def list_processing_runs(
    module: str | None = Query(default=None, min_length=2),
    db: Session = Depends(get_db),
):
    statement = select(ProcessingRun)

    if module:
        statement = statement.where(
            ProcessingRun.module == module
        )

    statement = statement.order_by(
        ProcessingRun.created_at.desc()
    )

    records = db.scalars(statement).all()

    return [
        _normalize_record_timestamps(record)
        for record in records
    ]


@router.get(
    "/runs/{run_id}",
    response_model=ProcessingRunRecord,
)
def get_processing_run(
    run_id: str,
    db: Session = Depends(get_db),
):
    record = db.get(ProcessingRun, run_id)

    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Processing run not found.",
        )

    return _normalize_record_timestamps(record)
