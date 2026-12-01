
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.api.v1.endpoints.evidence import _EVIDENCE_RECORDS


client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_evidence_records():
    _EVIDENCE_RECORDS.clear()
    yield
    _EVIDENCE_RECORDS.clear()


def test_create_evidence_record():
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


def test_list_evidence_records():
    payload = {
        "module": "groundwater",
        "source_name": "Sentinel-1",
    }

    client.post("/api/v1/evidence/", json=payload)

    response = client.get("/api/v1/evidence/")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_filter_evidence_by_module():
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


def test_get_evidence_by_id():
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


def test_missing_evidence_returns_404():
    response = client.get(
        "/api/v1/evidence/nonexistent-record"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Evidence record not found"


def test_invalid_evidence_returns_422():
    response = client.post(
        "/api/v1/evidence/",
        json={
            "module": "groundwater",
        },
    )

    assert response.status_code == 422
