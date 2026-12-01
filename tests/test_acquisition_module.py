
import pytest

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base
from app.models.acquisition import AcquisitionJob
from app.modules.acquisition import (
    create_acquisition_job,
    get_acquisition_job,
    list_acquisition_jobs,
)
from app.schemas.acquisition import AcquisitionJobCreate


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def make_request(source_id="sentinel1_slc"):
    return AcquisitionJobCreate(
        module="groundwater",
        source_id=source_id,
        start_date="2025-01-01",
        end_date="2025-03-31",
        bbox=[44.0, 15.0, 45.0, 16.0],
        purpose="Test groundwater data acquisition",
        metadata_only=True,
    )


def test_create_acquisition_job(db_session):
    job, source_info = create_acquisition_job(
        db_session,
        make_request(),
    )

    assert job.job_id is not None
    assert job.module == "groundwater"
    assert job.source_id == "sentinel1_slc"
    assert job.status == "queued"
    assert job.result_count == 0
    assert source_info["connection_status"] == "not_connected"


def test_created_job_is_persisted(db_session):
    job, _ = create_acquisition_job(
        db_session,
        make_request(),
    )

    saved_job = db_session.get(
        AcquisitionJob,
        job.job_id,
    )

    assert saved_job is not None
    assert saved_job.source_id == "sentinel1_slc"


def test_rejects_unknown_source(db_session):
    with pytest.raises(ValueError):
        create_acquisition_job(
            db_session,
            make_request("unknown_source"),
        )

    records = db_session.scalars(
        select(AcquisitionJob)
    ).all()

    assert records == []


def test_get_acquisition_job(db_session):
    job, _ = create_acquisition_job(
        db_session,
        make_request(),
    )

    retrieved = get_acquisition_job(
        db_session,
        job.job_id,
    )

    assert retrieved is not None
    assert retrieved.job_id == job.job_id


def test_get_missing_job_returns_none(db_session):
    result = get_acquisition_job(
        db_session,
        "missing-job-id",
    )

    assert result is None


def test_list_acquisition_jobs(db_session):
    create_acquisition_job(
        db_session,
        make_request(),
    )

    jobs = list_acquisition_jobs(db_session)

    assert len(jobs) == 1
    assert jobs[0].module == "groundwater"


def test_filter_acquisition_jobs_by_module(db_session):
    create_acquisition_job(
        db_session,
        make_request(),
    )

    jobs = list_acquisition_jobs(
        db_session,
        module="agriculture",
    )

    assert jobs == []
