
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_platform_data_catalog_endpoint():
    response = client.get(
        "/api/v1/data-catalog/"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["platform"] == "EPAY"
    assert data["catalog_version"] == "0.2.0"
    assert data["connection_status"] == "not_connected"

    modules = data["modules"]

    assert "groundwater" in modules
    assert "agriculture" in modules
    assert "irrigation" in modules
    assert "hazards" in modules


def test_groundwater_data_catalog_endpoint():
    response = client.get(
        "/api/v1/data-catalog/groundwater"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["module"] == "EPAY Groundwater Intelligence"
    assert data["catalog_version"] == "0.2.0"
    assert data["connection_status"] == "not_connected"

    sources = data["sources"]

    assert "sentinel1_slc" in sources
    assert "sentinel1_grd" in sources
    assert "chirps_v3" in sources
    assert "grace_fo" in sources


def test_grace_fo_limitations_are_documented():
    response = client.get(
        "/api/v1/data-catalog/groundwater"
    )

    data = response.json()
    grace = data["sources"]["grace_fo"]

    assert grace["status"] == "planned"
    assert any(
        "Coarse spatial resolution" in limitation
        for limitation in grace["limitations"]
    )

