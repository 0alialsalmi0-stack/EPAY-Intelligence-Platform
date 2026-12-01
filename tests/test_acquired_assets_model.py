
import pytest

from datetime import date

from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base
from app.models.acquisition import AcquisitionJob
from app.models.acquired_asset import AcquiredAsset


@pytest.fixture
def session():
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
        with TestingSession() as db:
            yield db
    finally:
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def create_job(session):
    job = AcquisitionJob(
        module="groundwater",
        source_id="sentinel1_slc",
        start_date=date(2025, 1, 1),
        end_date=date(2025, 1, 31),
        bbox=[44.0, 15.0, 45.0, 16.0],
        max_items=100,
        target_crs="EPSG:4326",
        metadata_only=True,
        purpose="Test acquired satellite asset model",
        status="running",
        result_count=0,
    )

    session.add(job)
    session.commit()
    session.refresh(job)

    return job


def create_asset(session, job_id):
    return AcquiredAsset(
        job_id=job_id,
        provider_id="copernicus_stac",
        source_id="sentinel1_slc",
        item_id="S1A_TEST_001",
        asset_key="measurement",
        remote_url="https://example.com/data.tif",
        media_type="image/tiff",
    )


def test_create_and_read_acquired_asset(session):
    job = create_job(session)

    asset = create_asset(session, job.job_id)

    session.add(asset)
    session.commit()
    session.refresh(asset)

    saved = session.get(
        AcquiredAsset,
        asset.asset_id,
    )

    assert saved is not None
    assert saved.job_id == job.job_id
    assert saved.provider_id == "copernicus_stac"
    assert saved.source_id == "sentinel1_slc"
    assert saved.item_id == "S1A_TEST_001"
    assert saved.asset_key == "measurement"
    assert saved.status == "discovered"
    assert saved.remote_url == "https://example.com/data.tif"
    assert saved.discovered_at is not None
    assert saved.download_started_at is None
    assert saved.downloaded_at is None


def test_asset_generates_unique_identifier(session):
    job = create_job(session)

    first = create_asset(session, job.job_id)
    second = create_asset(session, job.job_id)

    second.item_id = "S1A_TEST_002"

    session.add_all([first, second])
    session.commit()

    assert first.asset_id
    assert second.asset_id
    assert first.asset_id != second.asset_id


def test_duplicate_job_item_asset_key_is_rejected(session):
    job = create_job(session)

    first = create_asset(session, job.job_id)
    session.add(first)
    session.commit()

    duplicate = create_asset(session, job.job_id)
    session.add(duplicate)

    with pytest.raises(IntegrityError):
        session.commit()

    session.rollback()


def test_same_item_can_have_different_asset_keys(session):
    job = create_job(session)

    first = create_asset(session, job.job_id)

    second = create_asset(session, job.job_id)
    second.asset_key = "thumbnail"

    session.add_all([first, second])
    session.commit()

    assert first.item_id == second.item_id
    assert first.asset_key != second.asset_key


def test_asset_status_constraint_rejects_unknown_status(session):
    job = create_job(session)

    asset = create_asset(session, job.job_id)
    asset.status = "unknown_status"

    session.add(asset)

    with pytest.raises(IntegrityError):
        session.commit()

    session.rollback()


def test_negative_byte_size_is_rejected(session):
    job = create_job(session)

    asset = create_asset(session, job.job_id)
    asset.byte_size = -1

    session.add(asset)

    with pytest.raises(IntegrityError):
        session.commit()

    session.rollback()


def test_download_metadata_can_be_saved(session):
    job = create_job(session)

    asset = create_asset(session, job.job_id)
    asset.status = "downloaded"
    asset.storage_uri = "file:///epay/assets/test.tif"
    asset.byte_size = 2048
    asset.checksum_sha256 = "a" * 64

    session.add(asset)
    session.commit()
    session.refresh(asset)

    assert asset.status == "downloaded"
    assert asset.storage_uri == "file:///epay/assets/test.tif"
    assert asset.byte_size == 2048
    assert asset.checksum_sha256 == "a" * 64
