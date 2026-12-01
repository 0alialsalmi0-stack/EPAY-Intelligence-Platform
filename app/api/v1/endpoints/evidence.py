
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Query, status

from app.schemas.evidence import EvidenceRecord


router = APIRouter(
    prefix="/evidence",
    tags=["Evidence Engine"],
)

# Temporary in-memory storage.
# Records are lost when the application restarts.
_EVIDENCE_RECORDS: dict[str, EvidenceRecord] = {}


@router.post(
    "/",
    response_model=EvidenceRecord,
    status_code=status.HTTP_201_CREATED,
)
def create_evidence(record: EvidenceRecord):
    evidence_id = record.evidence_id or str(uuid4())

    saved_record = record.model_copy(
        update={"evidence_id": evidence_id}
    )

    _EVIDENCE_RECORDS[evidence_id] = saved_record

    return saved_record


@router.get(
    "/",
    response_model=list[EvidenceRecord],
)
def list_evidence(
    module: str | None = Query(default=None, min_length=2),
):
    records = list(_EVIDENCE_RECORDS.values())

    if module:
        records = [
            record
            for record in records
            if record.module == module
        ]

    return records


@router.get(
    "/{evidence_id}",
    response_model=EvidenceRecord,
)
def get_evidence(evidence_id: str):
    record = _EVIDENCE_RECORDS.get(evidence_id)

    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evidence record not found",
        )

    return record

