
from datetime import datetime, timezone

import httpx
import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.api.v1.endpoints import provider_search as endpoint
from app.modules.provider_contract import (
    ProviderItem,
    ProviderNotConfiguredError,
    ProviderSearchResult,
)


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(
        "app.main.init_db",
        lambda: None,
    )

    with TestClient(app) as test_client:
        yield test_client


def make_payload():
    return {
        "source_id": "sentinel2_l2a",
        "start_date": "2025-01-01",
        "end_date": "2025-01-31",
        "bbox": [44.0, 15.0, 45.0, 16.0],
        "cloud_cover_max": 20,
        "max_items": 10,
    }


def make_result():
    return ProviderSearchResult(
        provider_id="fake_provider",
        items=(
            ProviderItem(
                item_id="sentinel-test-001",
                source_id="sentinel2_l2a",
                acquired_at=datetime(
                    2025, 1, 15, tzinfo=timezone.utc
                ),
                bbox=(44.0, 15.0, 45.0, 16.0),
                metadata={
                    "collection": "sentinel-2-l2a",
                },
                assets={
                    "visual": "https://example.com/image.tif",
                },
            ),
        ),
        warnings=(),
    )


def test_provider_search_returns_normalized_metadata(
    client,
    monkeypatch,
):
    monkeypatch.setattr(
        endpoint,
        "search_provider",
        lambda request: make_result(),
    )

    response = client.post(
        "/api/v1/provider-search/",
        json=make_payload(),
    )

    assert response.status_code == 200

    data = response.json()

    assert data["provider_id"] == "fake_provider"
    assert len(data["items"]) == 1
    assert data["items"][0]["item_id"] == "sentinel-test-001"
    assert data["items"][0]["source_id"] == "sentinel2_l2a"
    assert data["items"][0]["metadata"]["collection"] == "sentinel-2-l2a"
    assert "visual" in data["items"][0]["assets"]


def test_provider_search_returns_empty_result(
    client,
    monkeypatch,
):
    monkeypatch.setattr(
        endpoint,
        "search_provider",
        lambda request: ProviderSearchResult(
            provider_id="fake_provider",
            items=(),
        ),
    )

    response = client.post(
        "/api/v1/provider-search/",
        json=make_payload(),
    )

    assert response.status_code == 200
    assert response.json()["items"] == []


def test_unknown_provider_source_returns_503(
    client,
    monkeypatch,
):
    def raise_not_configured(request):
        raise ProviderNotConfiguredError(
            "No provider supports this source."
        )

    monkeypatch.setattr(
        endpoint,
        "search_provider",
        raise_not_configured,
    )

    response = client.post(
        "/api/v1/provider-search/",
        json=make_payload(),
    )

    assert response.status_code == 503
    assert "No provider supports this source." in response.json()["detail"]


def test_invalid_provider_search_request_returns_422(client):
    payload = make_payload()
    payload["bbox"] = [45.0, 16.0, 44.0, 15.0]

    response = client.post(
        "/api/v1/provider-search/",
        json=payload,
    )

    assert response.status_code == 422


def test_invalid_date_range_returns_422(client):
    payload = make_payload()
    payload["start_date"] = "2025-02-01"
    payload["end_date"] = "2025-01-01"

    response = client.post(
        "/api/v1/provider-search/",
        json=payload,
    )

    assert response.status_code == 422


def test_provider_value_error_returns_422(
    client,
    monkeypatch,
):
    def raise_value_error(request):
        raise ValueError("Unsupported source.")

    monkeypatch.setattr(
        endpoint,
        "search_provider",
        raise_value_error,
    )

    response = client.post(
        "/api/v1/provider-search/",
        json=make_payload(),
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "Unsupported source."


def test_remote_provider_error_returns_502(
    client,
    monkeypatch,
):
    def raise_http_error(request):
        raise httpx.ConnectError(
            "Connection failed."
        )

    monkeypatch.setattr(
        endpoint,
        "search_provider",
        raise_http_error,
    )

    response = client.post(
        "/api/v1/provider-search/",
        json=make_payload(),
    )

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "Satellite metadata provider request failed."
    )


def test_cloud_cover_out_of_range_returns_422(client):
    payload = make_payload()
    payload["cloud_cover_max"] = 150

    response = client.post(
        "/api/v1/provider-search/",
        json=payload,
    )

    assert response.status_code == 422


def test_max_items_out_of_range_returns_422(client):
    payload = make_payload()
    payload["max_items"] = 600

    response = client.post(
        "/api/v1/provider-search/",
        json=payload,
    )

    assert response.status_code == 422
