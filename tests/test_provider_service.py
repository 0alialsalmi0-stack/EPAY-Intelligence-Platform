
from datetime import date, datetime, timezone

import pytest

from app.modules.provider_contract import (
    DataProvider,
    ProviderItem,
    ProviderNotConfiguredError,
    ProviderSearchRequest,
    ProviderSearchResult,
)
from app.modules.provider_registry import ProviderRegistry
from app.modules.provider_service import search_provider


class FakeProvider(DataProvider):
    @property
    def provider_id(self):
        return "fake_provider"

    @property
    def supported_source_ids(self):
        return ("sentinel2_l2a",)

    def search(self, request):
        return ProviderSearchResult(
            provider_id=self.provider_id,
            items=(
                ProviderItem(
                    item_id="test-item-001",
                    source_id=request.source_id,
                    acquired_at=datetime(
                        2026, 1, 1, tzinfo=timezone.utc
                    ),
                ),
            ),
        )


def make_request():
    return ProviderSearchRequest(
        source_id="sentinel2_l2a",
        start_date=date(2026, 1, 1),
        end_date=date(2026, 1, 31),
        bbox=(44.0, 15.0, 45.0, 16.0),
        max_items=10,
    )


def make_registry():
    registry = ProviderRegistry()
    registry.register(FakeProvider())
    return registry


def test_search_provider_returns_normalized_result():
    result = search_provider(
        make_request(),
        make_registry(),
    )

    assert result.provider_id == "fake_provider"
    assert len(result.items) == 1
    assert result.items[0].item_id == "test-item-001"


def test_search_provider_uses_registered_source():
    result = search_provider(
        make_request(),
        make_registry(),
    )

    assert result.items[0].source_id == "sentinel2_l2a"


def test_search_provider_rejects_unregistered_source():
    request = make_request()
    registry = ProviderRegistry()

    with pytest.raises(ProviderNotConfiguredError):
        search_provider(request, registry)


def test_search_provider_rejects_wrong_provider_identity():
    class WrongIdentityProvider(FakeProvider):
        def search(self, request):
            return ProviderSearchResult(
                provider_id="unexpected_provider",
                items=(),
            )

    registry = ProviderRegistry()
    registry.register(WrongIdentityProvider())

    with pytest.raises(ValueError):
        search_provider(make_request(), registry)


def test_search_provider_rejects_too_many_items():
    class ExcessiveProvider(FakeProvider):
        def search(self, request):
            items = tuple(
                ProviderItem(
                    item_id=f"item-{index}",
                    source_id=request.source_id,
                    acquired_at=datetime(
                        2026, 1, 1, tzinfo=timezone.utc
                    ),
                )
                for index in range(request.max_items + 1)
            )

            return ProviderSearchResult(
                provider_id=self.provider_id,
                items=items,
            )

    registry = ProviderRegistry()
    registry.register(ExcessiveProvider())

    with pytest.raises(ValueError):
        search_provider(make_request(), registry)


def test_search_provider_rejects_wrong_source_items():
    class WrongSourceProvider(FakeProvider):
        def search(self, request):
            return ProviderSearchResult(
                provider_id=self.provider_id,
                items=(
                    ProviderItem(
                        item_id="wrong-source",
                        source_id="sentinel1_slc",
                        acquired_at=datetime(
                            2026, 1, 1, tzinfo=timezone.utc
                        ),
                    ),
                ),
            )

    registry = ProviderRegistry()
    registry.register(WrongSourceProvider())

    with pytest.raises(ValueError):
        search_provider(make_request(), registry)
