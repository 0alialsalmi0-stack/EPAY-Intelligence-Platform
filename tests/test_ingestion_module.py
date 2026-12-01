
import pytest

from app.modules.ingestion import resolve_acquisition_source
from app.schemas.ingestion import DataAcquisitionRequest


def make_request(module, source_id):
    return DataAcquisitionRequest(
        module=module,
        source_id=source_id,
        start_date="2025-01-01",
        end_date="2025-03-31",
        bbox=[44.0, 15.0, 45.0, 16.0],
        purpose="Testing EPAY data source resolution",
        metadata_only=True,
    )


def test_resolves_valid_groundwater_source():
    request = make_request(
        "groundwater",
        "sentinel1_slc",
    )

    result = resolve_acquisition_source(request)

    assert result["module"] == "groundwater"
    assert result["source_id"] == "sentinel1_slc"
    assert result["source"]["product"] == "Sentinel-1 Level-1 SLC"
    assert result["connection_status"] == "not_connected"
    assert result["acquisition_status"] == "not_started"


def test_resolves_valid_agriculture_source():
    request = make_request(
        "agriculture",
        "sentinel2_l2a",
    )

    result = resolve_acquisition_source(request)

    assert result["module"] == "agriculture"
    assert result["source_id"] == "sentinel2_l2a"


def test_rejects_unknown_source():
    request = make_request(
        "groundwater",
        "unknown_satellite",
    )

    with pytest.raises(ValueError):
        resolve_acquisition_source(request)


def test_rejects_source_from_wrong_module():
    request = make_request(
        "groundwater",
        "sentinel2_l2a",
    )

    with pytest.raises(ValueError):
        resolve_acquisition_source(request)


def test_resolves_valid_hazard_source():
    request = make_request(
        "hazards",
        "sentinel1_flood",
    )

    result = resolve_acquisition_source(request)

    assert result["module"] == "hazards"
    assert result["source_id"] == "sentinel1_flood"


def test_resolves_valid_irrigation_source():
    request = make_request(
        "irrigation",
        "era5_land",
    )

    result = resolve_acquisition_source(request)

    assert result["module"] == "irrigation"
    assert result["source_id"] == "era5_land"
