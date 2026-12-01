
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.evidence import Evidence
from app.schemas.evidence import EvidenceRecord


router = APIRouter(
    prefix="/evidence",
    tags=["Evidence Engine"],
)


@router.post(
    "/",
    response_model=EvidenceRecord,
    status_code=status.HTTP_201_CREATED,
)
def create_evidence(
    record: EvidenceRecord,
    db: Session = Depends(get_db),
):
    evidence_id = record.evidence_id or str(uuid4())

    data = record.model_dump(exclude={"evidence_id"})
    data["data_status"] = record.data_status.value
    data["validation_status"] = record.validation_status.value

    db_record = Evidence(
        evidence_id=evidence_id,
        **data,
    )

    db.add(db_record)
    db.commit()
    db.refresh(db_record)

    return db_record


@router.get(
    "/",
    response_model=list[EvidenceRecord],
)
def list_evidence(
    module: str | None = Query(default=None, min_length=2),
    db: Session = Depends(get_db),
):
    statement = select(Evidence)

    if module:
        statement = statement.where(Evidence.module == module)

    records = db.scalars(statement).all()

    return records


@router.get(
    "/{evidence_id}",
    response_model=EvidenceRecord,
)
def get_evidence(
    evidence_id: str,
    db: Session = Depends(get_db),
):
    record = db.get(Evidence, evidence_id)

    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evidence record not found",
        )

    return record


