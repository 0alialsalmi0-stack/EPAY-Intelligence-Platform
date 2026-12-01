
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def valid_payload():
    return {
        "module": "groundwater",
        "source_id": "sentinel1_slc",
        "start_date": "2025-01-01",
        "end_date": "2025-03-31",
        "bbox": [44.0, 15.0, 45.0, 16.0],
        "purpose": "Validate groundwater data acquisition request",
        "metadata_only": True,
    }


def test_validate_valid_acquisition_request():
    response = client.post(
        "/api/v1/ingestion/validate",
        json=valid_payload(),
    )

    assert response.status_code == 200

    data = response.json()

    assert data["request_valid"] is True
    assert data["acquisition"]["module"] == "groundwater"
    assert data["acquisition"]["source_id"] == "sentinel1_slc"
    assert data["data_downloaded"] is False


def test_validate_unknown_source():
    payload = valid_payload()
    payload["source_id"] = "unknown_source"

    response = client.post(
        "/api/v1/ingestion/validate",
        json=payload,
    )

    assert response.status_code == 422


def test_validate_invalid_date_range():
    payload = valid_payload()
    payload["start_date"] = "2025-04-01"
    payload["end_date"] = "2025-01-01"

    response = client.post(
        "/api/v1/ingestion/validate",
        json=payload,
    )

    assert response.status_code == 422


def test_validate_invalid_bounding_box():
    payload = valid_payload()
    payload["bbox"] = [45.0, 16.0, 44.0, 15.0]

    response = client.post(
        "/api/v1/ingestion/validate",
        json=payload,
    )

    assert response.status_code == 422


def test_validate_rejects_extra_fields():
    payload = valid_payload()
    payload["unexpected"] = "not allowed"

    response = client.post(
        "/api/v1/ingestion/validate",
        json=payload,
    )

    assert response.status_code == 422
