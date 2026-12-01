
import pytest
from pydantic import ValidationError

from app.schemas.ingestion import (
    AcquisitionModule,
    DataAcquisitionRequest,
)


def valid_request_data():
    return {
        "module": "groundwater",
        "source_id": "sentinel1_slc",
        "start_date": "2025-01-01",
        "end_date": "2025-03-31",
        "bbox": [44.0, 15.0, 45.0, 16.0],
        "cloud_cover_max": 20,
        "max_items": 50,
        "target_crs": "EPSG:4326",
        "metadata_only": True,
        "purpose": "Historical groundwater deformation study",
    }


def test_valid_acquisition_request():
    request = DataAcquisitionRequest(**valid_request_data())

    assert request.module == AcquisitionModule.GROUNDWATER
    assert request.source_id == "sentinel1_slc"
    assert request.bbox == [44.0, 15.0, 45.0, 16.0]


def test_rejects_reversed_dates():
    data = valid_request_data()
    data["start_date"] = "2025-04-01"
    data["end_date"] = "2025-03-01"

    with pytest.raises(ValidationError):
        DataAcquisitionRequest(**data)


@pytest.mark.parametrize(
    "bbox",
    [
        [181, 15, 182, 16],
        [44, -91, 45, 16],
        [45, 15, 44, 16],
        [44, 16, 45, 15],
        [44, 15, 45],
        [44, 15, 45, 16, 17],
    ],
)
def test_rejects_invalid_bounding_boxes(bbox):
    data = valid_request_data()
    data["bbox"] = bbox

    with pytest.raises(ValidationError):
        DataAcquisitionRequest(**data)


def test_rejects_cloud_cover_above_100():
    data = valid_request_data()
    data["cloud_cover_max"] = 101

    with pytest.raises(ValidationError):
        DataAcquisitionRequest(**data)


def test_rejects_unknown_fields():
    data = valid_request_data()
    data["unapproved_parameter"] = True

    with pytest.raises(ValidationError):
        DataAcquisitionRequest(**data)


def test_rejects_invalid_source_id():
    data = valid_request_data()
    data["source_id"] = "Sentinel-1 SLC"

    with pytest.raises(ValidationError):
        DataAcquisitionRequest(**data)


def test_rejects_zero_or_excessive_max_items():
    for value in (0, 501):
        data = valid_request_data()
        data["max_items"] = value

        with pytest.raises(ValidationError):
            DataAcquisitionRequest(**data)
