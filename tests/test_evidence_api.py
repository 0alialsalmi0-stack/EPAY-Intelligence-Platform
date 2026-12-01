
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import Base, get_db
from app.models.evidence import Evidence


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


def test_create_evidence_record(client):
    payload = {
        "module": "groundwater",
        "source_name": "Sentinel-1",
        "product_name": "SLC",
        "data_status": "planned",
        "validation_status": "exploratory",
    }

    response = client.post(
        "/api/v1/evidence/",
        json=payload,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["module"] == "groundwater"
    assert data["source_name"] == "Sentinel-1"
    assert data["evidence_id"] is not None


def test_list_evidence_records(client):
    payload = {
        "module": "groundwater",
        "source_name": "Sentinel-1",
    }

    client.post("/api/v1/evidence/", json=payload)

    response = client.get("/api/v1/evidence/")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_filter_evidence_by_module(client):
    client.post(
        "/api/v1/evidence/",
        json={
            "module": "groundwater",
            "source_name": "Sentinel-1",
        },
    )

    client.post(
        "/api/v1/evidence/",
        json={
            "module": "agriculture",
            "source_name": "Sentinel-2",
        },
    )

    response = client.get(
        "/api/v1/evidence/?module=groundwater"
    )

    assert response.status_code == 200

    records = response.json()

    assert len(records) == 1
    assert records[0]["module"] == "groundwater"


def test_get_evidence_by_id(client):
    create_response = client.post(
        "/api/v1/evidence/",
        json={
            "module": "groundwater",
            "source_name": "Sentinel-1",
        },
    )

    evidence_id = create_response.json()["evidence_id"]

    response = client.get(
        f"/api/v1/evidence/{evidence_id}"
    )

    assert response.status_code == 200
    assert response.json()["evidence_id"] == evidence_id


def test_missing_evidence_returns_404(client):
    response = client.get(
        "/api/v1/evidence/nonexistent-record"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Evidence record not found"


def test_invalid_evidence_returns_422(client):
    response = client.post(
        "/api/v1/evidence/",
        json={
            "module": "groundwater",
        },
    )

    assert response.status_code == 422


def test_api_rejects_reversed_period(client):
    response = client.post(
        "/api/v1/evidence/",
        json={
            "module": "groundwater",
            "source_name": "Sentinel-1",
            "period_start": "2025-06-01",
            "period_end": "2025-05-01",
        },
    )

    assert response.status_code == 422


def test_api_rejects_confidence_without_basis(client):
    response = client.post(
        "/api/v1/evidence/",
        json={
            "module": "groundwater",
            "source_name": "Sentinel-1",
            "confidence_score": 0.85,
        },
    )

    assert response.status_code == 422


def test_api_accepts_documented_confidence(client):
    response = client.post(
        "/api/v1/evidence/",
        json={
            "module": "groundwater",
            "source_name": "Sentinel-1",
            "confidence_score": 0.85,
            "confidence_basis": (
                "Illustrative score based on documented "
                "input completeness and quality checks."
            ),
        },
    )

    assert response.status_code == 201
    assert response.json()["confidence_score"] == 0.85


def test_invalid_evidence_is_not_stored(client):
    response = client.post(
        "/api/v1/evidence/",
        json={
            "module": "groundwater",
            "source_name": "Sentinel-1",
            "period_start": "2025-06-01",
            "period_end": "2025-05-01",
        },
    )

    assert response.status_code == 422

    records = client.get("/api/v1/evidence/")

    assert records.status_code == 200
    assert records.json() == []
