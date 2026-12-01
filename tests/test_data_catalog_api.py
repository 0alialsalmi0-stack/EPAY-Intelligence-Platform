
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


def test_all_catalog_sources_have_required_metadata():
    response = client.get(
        "/api/v1/data-catalog/"
    )

    assert response.status_code == 200

    data = response.json()

    for module_name, sources in data["modules"].items():
        assert isinstance(sources, dict), module_name

        for source_id, source in sources.items():
            assert source.get("provider"), (
                module_name,
                source_id,
            )

            assert source.get("product"), (
                module_name,
                source_id,
            )

            assert source.get("purpose"), (
                module_name,
                source_id,
            )

            assert source.get("status") == "planned", (
                module_name,
                source_id,
            )

            assert source.get("limitations"), (
                module_name,
                source_id,
            )


def test_catalog_does_not_claim_satellite_connections():
    response = client.get(
        "/api/v1/data-catalog/"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["connection_status"] == "not_connected"

    for sources in data["modules"].values():
        for source in sources.values():
            assert source["status"] == "planned"


def test_all_catalog_sources_have_complete_technical_metadata():
    response = client.get(
        "/api/v1/data-catalog/"
    )

    assert response.status_code == 200

    data = response.json()

    for module_name, sources in data["modules"].items():
        for source_id, source in sources.items():
            assert source.get("source_url", "").startswith(
                "https://"
            ), (module_name, source_id)

            assert source.get("spatial_resolution"), (
                module_name,
                source_id,
            )

            assert source.get("temporal_resolution"), (
                module_name,
                source_id,
            )

            assert source.get("coverage"), (
                module_name,
                source_id,
            )

            assert source.get("metadata_note"), (
                module_name,
                source_id,
            )


def test_sentinel2_coverage_metadata_is_consistent():
    response = client.get(
        "/api/v1/data-catalog/"
    )

    data = response.json()

    sentinel2_sources = [
        data["modules"]["agriculture"]["sentinel2_l2a"],
        data["modules"]["irrigation"]["sentinel2_crop"],
        data["modules"]["hazards"]["sentinel2_hazards"],
    ]

    for source in sentinel2_sources:
        coverage = source["coverage"]

        assert "56 degrees south" in coverage
        assert "84 degrees north" in coverage


def test_gpm_coverage_metadata_is_consistent():
    response = client.get(
        "/api/v1/data-catalog/"
    )

    data = response.json()

    gpm_sources = [
        data["modules"]["irrigation"]["gpm_imerg"],
        data["modules"]["hazards"]["gpm_rainfall"],
    ]

    for source in gpm_sources:
        coverage = source["coverage"]

        assert "60 degrees north" in coverage
        assert "60 degrees south" in coverage
