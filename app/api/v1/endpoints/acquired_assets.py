
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.acquired_assets import (
    get_asset,
    list_assets,
    register_asset,
    update_asset_status,
)
from app.schemas.acquired_asset import (
    AcquiredAssetCreate,
    AcquiredAssetRecord,
    AcquiredAssetStatusUpdate,
)


router = APIRouter(
    prefix="/acquisition",
    tags=["Acquired Satellite Assets"],
)


@router.post(
    "/jobs/{job_id}/assets",
    response_model=AcquiredAssetRecord,
    status_code=status.HTTP_201_CREATED,
)
def create_asset(
    job_id: str,
    request: AcquiredAssetCreate,
    db: Session = Depends(get_db),
):
    try:
        return register_asset(
            db,
            job_id,
            request,
        )
    except ValueError as exc:
        message = str(exc)

        code = (
            status.HTTP_404_NOT_FOUND
            if message == "Acquisition job not found."
            else status.HTTP_409_CONFLICT
        )

        raise HTTPException(
            status_code=code,
            detail=message,
        ) from exc


@router.get(
    "/jobs/{job_id}/assets",
    response_model=list[AcquiredAssetRecord],
)
def get_job_assets(
    job_id: str,
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return list_assets(
        db,
        job_id,
        limit,
    )


@router.get(
    "/assets/{asset_id}",
    response_model=AcquiredAssetRecord,
)
def get_asset_details(
    asset_id: str,
    db: Session = Depends(get_db),
):
    asset = get_asset(db, asset_id)

    if asset is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Acquired asset not found.",
        )

    return asset


@router.patch(
    "/assets/{asset_id}/status",
    response_model=AcquiredAssetRecord,
)
def change_asset_status(
    asset_id: str,
    update: AcquiredAssetStatusUpdate,
    db: Session = Depends(get_db),
):
    try:
        asset = update_asset_status(
            db,
            asset_id,
            update,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    if asset is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Acquired asset not found.",
        )

    return asset
