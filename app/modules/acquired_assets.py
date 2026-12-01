
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.acquisition import AcquisitionJob
from app.models.acquired_asset import AcquiredAsset
from app.schemas.acquired_asset import (
    AcquiredAssetCreate,
    AcquiredAssetStatus,
    AcquiredAssetStatusUpdate,
)


def register_asset(
    db: Session,
    job_id: str,
    request: AcquiredAssetCreate,
) -> AcquiredAsset:
    job = db.get(AcquisitionJob, job_id)

    if job is None:
        raise ValueError("Acquisition job not found.")

    if job.status != "running":
        raise ValueError(
            "Assets can only be registered for running jobs."
        )

    if request.source_id != job.source_id:
        raise ValueError(
            "Asset source_id does not match acquisition job."
        )

    existing = db.scalar(
        select(AcquiredAsset).where(
            AcquiredAsset.job_id == job_id,
            AcquiredAsset.item_id == request.item_id,
            AcquiredAsset.asset_key == request.asset_key,
        )
    )

    if existing is not None:
        return existing

    asset = AcquiredAsset(
        job_id=job_id,
        **request.model_dump(),
        status=AcquiredAssetStatus.DISCOVERED.value,
    )

    try:
        db.add(asset)
        db.commit()
        db.refresh(asset)
    except Exception:
        db.rollback()
        raise

    return asset


def get_asset(
    db: Session,
    asset_id: str,
) -> AcquiredAsset | None:
    return db.get(AcquiredAsset, asset_id)


def list_assets(
    db: Session,
    job_id: str,
    limit: int = 100,
) -> list[AcquiredAsset]:
    statement = (
        select(AcquiredAsset)
        .where(AcquiredAsset.job_id == job_id)
        .order_by(AcquiredAsset.discovered_at.desc())
        .limit(limit)
    )

    return list(db.scalars(statement).all())


def update_asset_status(
    db: Session,
    asset_id: str,
    update: AcquiredAssetStatusUpdate,
) -> AcquiredAsset | None:
    asset = db.get(AcquiredAsset, asset_id)

    if asset is None:
        return None

    current = AcquiredAssetStatus(asset.status)
    target = update.status

    allowed_transitions = {
        AcquiredAssetStatus.DISCOVERED: {
            AcquiredAssetStatus.QUEUED,
            AcquiredAssetStatus.SKIPPED,
        },
        AcquiredAssetStatus.QUEUED: {
            AcquiredAssetStatus.DOWNLOADING,
            AcquiredAssetStatus.SKIPPED,
        },
        AcquiredAssetStatus.DOWNLOADING: {
            AcquiredAssetStatus.DOWNLOADED,
            AcquiredAssetStatus.FAILED,
        },
        AcquiredAssetStatus.DOWNLOADED: set(),
        AcquiredAssetStatus.FAILED: set(),
        AcquiredAssetStatus.SKIPPED: set(),
    }

    if target not in allowed_transitions[current]:
        raise ValueError(
            f"Invalid asset transition: "
            f"{current.value} -> {target.value}"
        )

    now = datetime.now(timezone.utc)

    if target == AcquiredAssetStatus.DOWNLOADING:
        asset.download_started_at = now

    elif target == AcquiredAssetStatus.DOWNLOADED:
        asset.storage_uri = update.storage_uri
        asset.byte_size = update.byte_size
        asset.checksum_sha256 = update.checksum_sha256
        asset.downloaded_at = now

    elif target == AcquiredAssetStatus.FAILED:
        asset.error_message = update.error_message

    asset.status = target.value

    try:
        db.commit()
        db.refresh(asset)
    except Exception:
        db.rollback()
        raise

    return asset
