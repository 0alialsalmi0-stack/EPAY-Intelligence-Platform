
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_groundwater_module_status():
    response = client.get("/api/v1/groundwater/")

    assert response.status_code == 200

    data = response.json()

    assert data["module"] == "EPAY Groundwater Intelligence"
    assert data["status"] == "development"


def test_groundwater_assessment_submission():
    payload = {
        "area_name": "Sana'a Basin",
        "indicators": [
            "geology",
            "terrain",
            "rainfall"
        ],
        "assessment_level": "exploratory",
        "data_gaps": [
            "No independent well inventory available"
        ],
        "limitations": [
            "Satellite indicators do not confirm well locations"
        ]
    }

    response = client.post(
        "/api/v1/groundwater/assess",
        json=payload
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "received"
    assert data["assessment"]["area_name"] == "Sana'a Basin"
    assert data["assessment"]["well_location_confirmed"] is False
    assert data["assessment"]["water_depth_m"] is None
