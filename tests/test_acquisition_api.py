import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app


@pytest.fixture
def client(monkeypatch):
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

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    monkeypatch.setattr(
        "app.main.init_db",
        lambda: None,
    )

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def make_payload(source_id="sentinel1_slc"):
    return {
        "module": "groundwater",
        "source_id": source_id,
        "start_date": "2025-01-01",
        "end_date": "2025-03-31",
        "bbox": [44.0, 15.0, 45.0, 16.0],
        "purpose": "Test groundwater data acquisition",
        "metadata_only": True,
    }


def test_create_acquisition_job_endpoint(client):
    response = client.post(
        "/api/v1/acquisition/jobs",
        json=make_payload(),
    )

    assert response.status_code == 201

    data = response.json()

    assert data["module"] == "groundwater"
    assert data["source_id"] == "sentinel1_slc"
    assert data["status"] == "queued"
    assert data["result_count"] == 0
    assert data["job_id"]


def test_list_acquisition_jobs_endpoint(client):
    client.post(
        "/api/v1/acquisition/jobs",
        json=make_payload(),
    )

    response = client.get(
        "/api/v1/acquisition/jobs"
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_acquisition_job_endpoint(client):
    created = client.post(
        "/api/v1/acquisition/jobs",
        json=make_payload(),
    )

    job_id = created.json()["job_id"]

    response = client.get(
        f"/api/v1/acquisition/jobs/{job_id}"
    )

    assert response.status_code == 200
    assert response.json()["job_id"] == job_id


def test_unknown_acquisition_source_returns_422(client):
    response = client.post(
        "/api/v1/acquisition/jobs",
        json=make_payload("unknown_source"),
    )

    assert response.status_code == 422


def test_missing_acquisition_job_returns_404(client):
    response = client.get(
        "/api/v1/acquisition/jobs/missing-job-id"
    )

    assert response.status_code == 404


def test_invalid_acquisition_payload_returns_422(client):
    payload = make_payload()
    payload["bbox"] = [44.0, 15.0, 43.0, 16.0]

    response = client.post(
        "/api/v1/acquisition/jobs",
        json=payload,
    )

    assert response.status_code == 422
