
from datetime import date

import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base
from app.models.acquisition import AcquisitionJob
from app.models.acquired_asset import AcquiredAsset
from app.modules.acquired_assets import (
    get_asset,
    list_assets,
    register_asset,
    update_asset_status,
)
from app.schemas.acquired_asset import (
    AcquiredAssetCreate,
    AcquiredAssetStatusUpdate,
)


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    TestingSession = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    try:
        with TestingSession() as session:
            yield session
    finally:
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def create_job(db, status="running", source_id="sentinel1_slc"):
    job = AcquisitionJob(
        module="groundwater",
        source_id=source_id,
        start_date=date(2025, 1, 1),
        end_date=date(2025, 1, 31),
        bbox=[44.0, 15.0, 45.0, 16.0],
        max_items=100,
        target_crs="EPSG:4326",
        metadata_only=True,
        purpose="Test acquired asset module",
        status=status,
        result_count=0,
    )

    db.add(job)
    db.commit()
    db.refresh(job)

    return job


def create_request(item_id="S1A_TEST_001", asset_key="measurement"):
    return AcquiredAssetCreate(
        provider_id="copernicus_stac",
        source_id="sentinel1_slc",
        item_id=item_id,
        asset_key=asset_key,
        remote_url="https://example.com/data.tif",
        media_type="image/tiff",
    )


def test_register_asset_successfully(db):
    job = create_job(db)

    asset = register_asset(
        db,
        job.job_id,
        create_request(),
    )

    assert asset.job_id == job.job_id
    assert asset.item_id == "S1A_TEST_001"
    assert asset.status == "discovered"


def test_register_asset_rejects_unknown_job(db):
    with pytest.raises(ValueError, match="not found"):
        register_asset(
            db,
            "unknown-job",
            create_request(),
        )


def test_register_asset_requires_running_job(db):
    job = create_job(db, status="queued")

    with pytest.raises(ValueError, match="running jobs"):
        register_asset(
            db,
            job.job_id,
            create_request(),
        )


def test_register_asset_requires_matching_source(db):
    job = create_job(db, source_id="sentinel1_slc")

    request = AcquiredAssetCreate(
        provider_id="copernicus_stac",
        source_id="sentinel1_grd",
        item_id="S1A_TEST_001",
        asset_key="measurement",
        remote_url="https://example.com/data.tif",
        media_type="image/tiff",
    )

    with pytest.raises(ValueError, match="does not match"):
        register_asset(db, job.job_id, request)


def test_register_asset_is_idempotent(db):
    job = create_job(db)

    first = register_asset(
        db,
        job.job_id,
        create_request(),
    )

    second = register_asset(
        db,
        job.job_id,
        create_request(),
    )

    assert first.asset_id == second.asset_id

    assets = list_assets(db, job.job_id)

    assert len(assets) == 1


def test_get_asset_returns_none_for_unknown_id(db):
    assert get_asset(db, "unknown-asset") is None


def test_list_assets_filters_by_job_and_limit(db):
    first_job = create_job(db)
    second_job = create_job(db)

    register_asset(
        db,
        first_job.job_id,
        create_request("ITEM_001"),
    )

    register_asset(
        db,
        first_job.job_id,
        create_request("ITEM_002"),
    )

    register_asset(
        db,
        second_job.job_id,
        create_request("ITEM_003"),
    )

    results = list_assets(
        db,
        first_job.job_id,
        limit=1,
    )

    assert len(results) == 1
    assert all(
        item.job_id == first_job.job_id
        for item in results
    )


def test_asset_download_lifecycle(db):
    job = create_job(db)

    asset = register_asset(
        db,
        job.job_id,
        create_request(),
    )

    queued = update_asset_status(
        db,
        asset.asset_id,
        AcquiredAssetStatusUpdate(status="queued"),
    )

    assert queued.status == "queued"

    downloading = update_asset_status(
        db,
        asset.asset_id,
        AcquiredAssetStatusUpdate(status="downloading"),
    )

    assert downloading.status == "downloading"
    assert downloading.download_started_at is not None

    downloaded = update_asset_status(
        db,
        asset.asset_id,
        AcquiredAssetStatusUpdate(
            status="downloaded",
            storage_uri="file:///epay/assets/test.tif",
            byte_size=2048,
            checksum_sha256="a" * 64,
        ),
    )

    assert downloaded.status == "downloaded"
    assert downloaded.storage_uri == "file:///epay/assets/test.tif"
    assert downloaded.byte_size == 2048
    assert downloaded.checksum_sha256 == "a" * 64
    assert downloaded.downloaded_at is not None


def test_asset_can_be_marked_failed(db):
    job = create_job(db)

    asset = register_asset(
        db,
        job.job_id,
        create_request(),
    )

    update_asset_status(
        db,
        asset.asset_id,
        AcquiredAssetStatusUpdate(status="queued"),
    )

    update_asset_status(
        db,
        asset.asset_id,
        AcquiredAssetStatusUpdate(status="downloading"),
    )

    failed = update_asset_status(
        db,
        asset.asset_id,
        AcquiredAssetStatusUpdate(
            status="failed",
            error_message="Remote server unavailable.",
        ),
    )

    assert failed.status == "failed"
    assert failed.error_message == "Remote server unavailable."


def test_asset_can_be_skipped(db):
    job = create_job(db)

    asset = register_asset(
        db,
        job.job_id,
        create_request(),
    )

    skipped = update_asset_status(
        db,
        asset.asset_id,
        AcquiredAssetStatusUpdate(status="skipped"),
    )

    assert skipped.status == "skipped"


def test_invalid_status_transition_is_rejected(db):
    job = create_job(db)

    asset = register_asset(
        db,
        job.job_id,
        create_request(),
    )

    invalid_update = AcquiredAssetStatusUpdate(
        status="downloaded",
        storage_uri="file:///epay/assets/test.tif",
        byte_size=2048,
        checksum_sha256="a" * 64,
    )

    with pytest.raises(ValueError, match="Invalid asset transition"):
        update_asset_status(
            db,
            asset.asset_id,
            invalid_update,
        )


def test_terminal_asset_status_cannot_be_changed(db):
    job = create_job(db)

    asset = register_asset(
        db,
        job.job_id,
        create_request(),
    )

    update_asset_status(
        db,
        asset.asset_id,
        AcquiredAssetStatusUpdate(status="skipped"),
    )

    with pytest.raises(ValueError, match="Invalid asset transition"):
        update_asset_status(
            db,
            asset.asset_id,
            AcquiredAssetStatusUpdate(status="queued"),
        )


def test_update_unknown_asset_returns_none(db):
    result = update_asset_status(
        db,
        "unknown-asset",
        AcquiredAssetStatusUpdate(status="queued"),
    )

    assert result is None
