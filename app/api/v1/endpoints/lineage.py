
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.evidence import Evidence
from app.models.lineage import ProcessingRun
from app.schemas.lineage import ProcessingRunRecord


router = APIRouter(
    prefix="/lineage",
    tags=["Data Lineage"],
)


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

    return db_record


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

    return db.scalars(statement).all()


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

    return record
