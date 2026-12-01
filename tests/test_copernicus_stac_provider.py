
from datetime import date

import httpx
import pytest

from app.modules.copernicus_stac_provider import (
    CopernicusSTACProvider,
)
from app.modules.provider_contract import (
    ProviderSearchRequest,
)


def make_request(source_id="sentinel2_l2a"):
    return ProviderSearchRequest(
        source_id=source_id,
        start_date=date(2025, 1, 1),
        end_date=date(2025, 1, 31),
        bbox=(44.0, 15.0, 45.0, 16.0),
        cloud_cover_max=20,
        max_items=10,
    )


def make_client(handler):
    return httpx.Client(
        transport=httpx.MockTransport(handler)
    )


def test_provider_identity_and_supported_sources():
    provider = CopernicusSTACProvider()

    assert provider.provider_id == "copernicus_stac"
    assert "sentinel1_slc" in provider.supported_source_ids
    assert "sentinel2_l2a" in provider.supported_source_ids


def test_search_normalizes_stac_items():
    def handler(request):
        assert request.method == "POST"
        assert request.url.path == "/v1/search"

        payload = __import__("json").loads(request.content)

        assert payload["collections"] == ["sentinel-2-l2a"]
        assert payload["bbox"] == [44.0, 15.0, 45.0, 16.0]
        assert payload["limit"] == 10

        return httpx.Response(
            200,
            json={
                "features": [
                    {
                        "id": "scene-001",
                        "collection": "sentinel-2-l2a",
                        "bbox": [44.0, 15.0, 45.0, 16.0],
                        "properties": {
                            "datetime": "2025-01-15T10:30:00Z",
                            "eo:cloud_cover": 5,
                        },
                        "assets": {
                            "visual": {
                                "href": "https://example.com/visual.tif"
                            }
                        },
                    }
                ],
                "links": [],
            },
        )

    client = make_client(handler)
    provider = CopernicusSTACProvider(client=client)

    result = provider.search(make_request())

    assert result.provider_id == "copernicus_stac"
    assert len(result.items) == 1
    assert result.items[0].item_id == "scene-001"
    assert result.items[0].source_id == "sentinel2_l2a"
    assert result.items[0].bbox == (44.0, 15.0, 45.0, 16.0)
    assert "visual" in result.items[0].assets
    assert result.items[0].acquired_at.year == 2025

    client.close()


def test_invalid_stac_items_are_skipped_with_warning():
    def handler(request):
        return httpx.Response(
            200,
            json={
                "features": [
                    {
                        "id": "invalid-scene",
                        "properties": {},
                    }
                ],
                "links": [],
            },
        )

    client = make_client(handler)
    provider = CopernicusSTACProvider(client=client)

    result = provider.search(make_request())

    assert result.items == ()
    assert len(result.warnings) == 1
    assert "Skipped invalid STAC item" in result.warnings[0]

    client.close()


def test_unsupported_source_is_rejected():
    provider = CopernicusSTACProvider()

    with pytest.raises(ValueError):
        provider.search(
            make_request("unknown_source")
        )


def test_untrusted_pagination_url_is_rejected():
    provider = CopernicusSTACProvider()

    request = make_request()
    request = ProviderSearchRequest(
        source_id=request.source_id,
        start_date=request.start_date,
        end_date=request.end_date,
        bbox=request.bbox,
        cloud_cover_max=request.cloud_cover_max,
        max_items=request.max_items,
        page_token="https://malicious.example/v1/search",
    )

    with pytest.raises(ValueError):
        provider.search(request)
