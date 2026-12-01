
from datetime import datetime, timezone, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import Base, get_db


@pytest.fixture
def client():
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

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def create_evidence(client, source_name="Sentinel-1"):
    response = client.post(
        "/api/v1/evidence/",
        json={
            "module": "groundwater",
            "source_name": source_name,
        },
    )

    assert response.status_code == 201

    return response.json()["evidence_id"]


def test_create_processing_run_with_valid_evidence(client):
    evidence_id = create_evidence(client)

    response = client.post(
        "/api/v1/lineage/runs",
        json={
            "module": "groundwater",
            "operation": "interferometric_preprocessing",
            "algorithm_name": "EPAY InSAR workflow",
            "algorithm_version": "0.1.0",
            "input_evidence_ids": [evidence_id],
            "parameters": {
                "orbit": "ascending",
            },
            "limitations": [
                "Exploratory processing record",
            ],
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["run_id"] is not None
    assert data["input_evidence_ids"] == [evidence_id]
    assert data["execution_status"] == "planned"


def test_processing_run_rejects_unknown_evidence(client):
    response = client.post(
        "/api/v1/lineage/runs",
        json={
            "module": "groundwater",
            "operation": "test_operation",
            "algorithm_name": "test_algorithm",
            "algorithm_version": "1.0",
            "input_evidence_ids": [
                "missing-evidence-id",
            ],
        },
    )

    assert response.status_code == 422

    assert (
        "missing_evidence_ids"
        in response.json()["detail"]
    )


def test_processing_run_requires_evidence_reference(client):
    response = client.post(
        "/api/v1/lineage/runs",
        json={
            "module": "groundwater",
            "operation": "test_operation",
            "algorithm_name": "test_algorithm",
            "algorithm_version": "1.0",
        },
    )

    assert response.status_code == 422


def test_processing_run_rejects_duplicate_evidence_ids(client):
    evidence_id = create_evidence(client)

    response = client.post(
        "/api/v1/lineage/runs",
        json={
            "module": "groundwater",
            "operation": "test_operation",
            "algorithm_name": "test_algorithm",
            "algorithm_version": "1.0",
            "input_evidence_ids": [
                evidence_id,
                evidence_id,
            ],
        },
    )

    assert response.status_code == 422


def test_processing_run_requires_timestamps_for_success(client):
    evidence_id = create_evidence(client)

    response = client.post(
        "/api/v1/lineage/runs",
        json={
            "module": "groundwater",
            "operation": "test_operation",
            "algorithm_name": "test_algorithm",
            "algorithm_version": "1.0",
            "input_evidence_ids": [evidence_id],
            "execution_status": "succeeded",
        },
    )

    assert response.status_code == 422


def test_processing_run_requires_failure_reason(client):
    evidence_id = create_evidence(client)

    started = datetime.now(timezone.utc)
    completed = started + timedelta(minutes=1)

    response = client.post(
        "/api/v1/lineage/runs",
        json={
            "module": "groundwater",
            "operation": "test_operation",
            "algorithm_name": "test_algorithm",
            "algorithm_version": "1.0",
            "input_evidence_ids": [evidence_id],
            "execution_status": "failed",
            "started_at": started.isoformat(),
            "completed_at": completed.isoformat(),
        },
    )

    assert response.status_code == 422


def test_processing_run_rejects_reversed_timestamps(client):
    evidence_id = create_evidence(client)

    started = datetime.now(timezone.utc)
    completed = started - timedelta(minutes=1)

    response = client.post(
        "/api/v1/lineage/runs",
        json={
            "module": "groundwater",
            "operation": "test_operation",
            "algorithm_name": "test_algorithm",
            "algorithm_version": "1.0",
            "input_evidence_ids": [evidence_id],
            "execution_status": "succeeded",
            "started_at": started.isoformat(),
            "completed_at": completed.isoformat(),
        },
    )

    assert response.status_code == 422


def test_list_and_get_processing_runs(client):
    evidence_id = create_evidence(client)

    created = client.post(
        "/api/v1/lineage/runs",
        json={
            "module": "groundwater",
            "operation": "test_operation",
            "algorithm_name": "test_algorithm",
            "algorithm_version": "1.0",
            "input_evidence_ids": [evidence_id],
        },
    )

    assert created.status_code == 201

    run_id = created.json()["run_id"]

    listed = client.get(
        "/api/v1/lineage/runs?module=groundwater"
    )

    fetched = client.get(
        f"/api/v1/lineage/runs/{run_id}"
    )

    assert listed.status_code == 200
    assert len(listed.json()) == 1

    assert fetched.status_code == 200
    assert fetched.json()["run_id"] == run_id


def test_missing_processing_run_returns_404(client):
    response = client.get(
        "/api/v1/lineage/runs/unknown-run"
    )

    assert response.status_code == 404
