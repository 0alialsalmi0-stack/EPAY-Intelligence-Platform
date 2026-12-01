
from fastapi import APIRouter, HTTPException, status

from app.modules.ingestion import resolve_acquisition_source
from app.schemas.ingestion import DataAcquisitionRequest


router = APIRouter(
    prefix="/ingestion",
    tags=["Data Acquisition"],
)


@router.post(
    "/validate",
    status_code=status.HTTP_200_OK,
)
def validate_acquisition_request(
    request: DataAcquisitionRequest,
):
    try:
        result = resolve_acquisition_source(request)

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    return {
        "request_valid": True,
        "message": (
            "The acquisition request passed "
            "catalog validation."
        ),
        "acquisition": result,
        "data_downloaded": False,
    }
