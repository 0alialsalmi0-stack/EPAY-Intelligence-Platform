
from datetime import date, datetime, timezone

import pytest

from app.modules.provider_contract import (
    DataProvider,
    ProviderItem,
    ProviderSearchRequest,
    ProviderSearchResult,
)


def valid_request(**overrides):
    data = {
        "source_id": "sentinel1_slc",
        "start_date": date(2025, 1, 1),
        "end_date": date(2025, 1, 31),
        "bbox": (43.0, 14.0, 45.0, 16.0),
        "cloud_cover_max": 20,
        "max_items": 50,
    }
    data.update(overrides)
    return ProviderSearchRequest(**data)


def test_valid_provider_search_request():
    request = valid_request()

    assert request.source_id == "sentinel1_slc"
    assert request.max_items == 50


def test_request_rejects_reversed_dates():
    with pytest.raises(ValueError):
        valid_request(
            start_date=date(2025, 2, 1),
            end_date=date(2025, 1, 1),
        )


@pytest.mark.parametrize(
    "bbox",
    [
        (45.0, 14.0, 43.0, 16.0),
        (43.0, 16.0, 45.0, 14.0),
        (181.0, 14.0, 182.0, 16.0),
        (43.0, -91.0, 45.0, -90.0),
        (43.0, 14.0, 45.0),
    ],
)
def test_request_rejects_invalid_bbox(bbox):
    with pytest.raises(ValueError):
        valid_request(bbox=bbox)


@pytest.mark.parametrize("max_items", [0, 501])
def test_request_rejects_invalid_max_items(max_items):
    with pytest.raises(ValueError):
        valid_request(max_items=max_items)


@pytest.mark.parametrize("cloud_cover", [-1, 101])
def test_request_rejects_invalid_cloud_cover(cloud_cover):
    with pytest.raises(ValueError):
        valid_request(cloud_cover_max=cloud_cover)


def test_provider_item_stores_normalized_metadata():
    item = ProviderItem(
        item_id="scene-001",
        source_id="sentinel1_slc",
        acquired_at=datetime(
            2025, 1, 10, tzinfo=timezone.utc
        ),
        metadata={"orbit": "ascending"},
        assets={"data": "provider-asset-reference"},
    )

    assert item.item_id == "scene-001"
    assert item.metadata["orbit"] == "ascending"


def test_provider_search_result_structure():
    item = ProviderItem(
        item_id="scene-001",
        source_id="sentinel1_slc",
        acquired_at=datetime(
            2025, 1, 10, tzinfo=timezone.utc
        ),
    )

    result = ProviderSearchResult(
        provider_id="test-provider",
        items=(item,),
        warnings=("Test warning",),
    )

    assert result.provider_id == "test-provider"
    assert len(result.items) == 1
    assert result.warnings == ("Test warning",)


def test_data_provider_is_an_abstract_interface():
    with pytest.raises(TypeError):
        DataProvider()
