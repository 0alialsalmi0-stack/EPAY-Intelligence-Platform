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


def make_payload():
    return {
        "module": "groundwater",
        "source_id": "sentinel1_slc",
        "start_date": "2025-01-01",
        "end_date": "2025-03-31",
        "bbox": [44.0, 15.0, 45.0, 16.0],
        "purpose": "Test acquisition lifecycle",
        "metadata_only": True,
    }


def create_job(client):
    response = client.post(
        "/api/v1/acquisition/jobs",
        json=make_payload(),
    )
    assert response.status_code == 201
    return response.json()["job_id"]


def test_job_can_move_from_queued_to_running_to_succeeded(client):
    job_id = create_job(client)

    running = client.patch(
        f"/api/v1/acquisition/jobs/{job_id}/status",
        json={"status": "running"},
    )

    assert running.status_code == 200
    assert running.json()["status"] == "running"
    assert running.json()["started_at"] is not None

    succeeded = client.patch(
        f"/api/v1/acquisition/jobs/{job_id}/status",
        json={
            "status": "succeeded",
            "result_count": 12,
        },
    )

    assert succeeded.status_code == 200
    assert succeeded.json()["status"] == "succeeded"
    assert succeeded.json()["result_count"] == 12
    assert succeeded.json()["completed_at"] is not None


def test_job_can_move_from_running_to_failed(client):
    job_id = create_job(client)

    running = client.patch(
        f"/api/v1/acquisition/jobs/{job_id}/status",
        json={"status": "running"},
    )
    assert running.status_code == 200

    failed = client.patch(
        f"/api/v1/acquisition/jobs/{job_id}/status",
        json={
            "status": "failed",
            "error_message": "Provider request failed.",
        },
    )

    assert failed.status_code == 200
    assert failed.json()["status"] == "failed"
    assert failed.json()["error_message"] == "Provider request failed."
    assert failed.json()["completed_at"] is not None


def test_queued_job_cannot_succeed_directly(client):
    job_id = create_job(client)

    response = client.patch(
        f"/api/v1/acquisition/jobs/{job_id}/status",
        json={
            "status": "succeeded",
            "result_count": 5,
        },
    )

    assert response.status_code == 409


def test_completed_job_cannot_change_status(client):
    job_id = create_job(client)

    client.patch(
        f"/api/v1/acquisition/jobs/{job_id}/status",
        json={"status": "running"},
    )

    completed = client.patch(
        f"/api/v1/acquisition/jobs/{job_id}/status",
        json={
            "status": "succeeded",
            "result_count": 3,
        },
    )
    assert completed.status_code == 200

    second_update = client.patch(
        f"/api/v1/acquisition/jobs/{job_id}/status",
        json={"status": "running"},
    )

    assert second_update.status_code == 409


def test_unknown_job_status_update_returns_404(client):
    response = client.patch(
        "/api/v1/acquisition/jobs/unknown-job/status",
        json={"status": "running"},
    )

    assert response.status_code == 404


def test_failed_job_requires_error_message(client):
    job_id = create_job(client)

    client.patch(
        f"/api/v1/acquisition/jobs/{job_id}/status",
        json={"status": "running"},
    )

    response = client.patch(
        f"/api/v1/acquisition/jobs/{job_id}/status",
        json={"status": "failed"},
    )

    assert response.status_code == 422
