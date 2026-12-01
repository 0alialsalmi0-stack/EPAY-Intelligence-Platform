
import pytest

from app.modules.provider_contract import (
    DataProvider,
    ProviderNotConfiguredError,
)
from app.modules.provider_registry import ProviderRegistry


class FakeProvider(DataProvider):
    def __init__(self, provider_id, source_ids):
        self._provider_id = provider_id
        self._source_ids = source_ids

    @property
    def provider_id(self):
        return self._provider_id

    @property
    def supported_source_ids(self):
        return self._source_ids

    def search(self, request):
        raise NotImplementedError


def test_register_and_get_provider():
    registry = ProviderRegistry()
    provider = FakeProvider(
        "test-provider",
        ("sentinel1_slc",),
    )

    registry.register(provider)

    assert registry.get("test-provider") is provider


def test_duplicate_provider_is_rejected():
    registry = ProviderRegistry()
    provider = FakeProvider(
        "test-provider",
        ("sentinel1_slc",),
    )

    registry.register(provider)

    with pytest.raises(ValueError):
        registry.register(provider)


def test_unknown_provider_raises_error():
    registry = ProviderRegistry()

    with pytest.raises(ProviderNotConfiguredError):
        registry.get("unknown-provider")


def test_get_provider_for_source():
    registry = ProviderRegistry()
    provider = FakeProvider(
        "test-provider",
        ("sentinel1_slc", "sentinel1_grd"),
    )

    registry.register(provider)

    assert (
        registry.get_for_source("sentinel1_slc")
        is provider
    )


def test_unknown_source_raises_error():
    registry = ProviderRegistry()

    with pytest.raises(ProviderNotConfiguredError):
        registry.get_for_source("unknown_source")


def test_multiple_providers_for_same_source_are_rejected():
    registry = ProviderRegistry()

    registry.register(
        FakeProvider("provider-a", ("sentinel1_slc",))
    )
    registry.register(
        FakeProvider("provider-b", ("sentinel1_slc",))
    )

    with pytest.raises(ValueError):
        registry.get_for_source("sentinel1_slc")


def test_list_provider_ids_is_sorted():
    registry = ProviderRegistry()

    registry.register(
        FakeProvider("provider-b", ("source_b",))
    )
    registry.register(
        FakeProvider("provider-a", ("source_a",))
    )

    assert registry.list_provider_ids() == (
        "provider-a",
        "provider-b",
    )


def test_has_source():
    registry = ProviderRegistry()
    registry.register(
        FakeProvider("test-provider", ("sentinel1_slc",))
    )

    assert registry.has_source("sentinel1_slc")
    assert not registry.has_source("unknown_source")


def test_provider_without_sources_is_rejected():
    registry = ProviderRegistry()

    with pytest.raises(ValueError):
        registry.register(
            FakeProvider("empty-provider", ())
        )


def test_provider_with_duplicate_sources_is_rejected():
    registry = ProviderRegistry()

    with pytest.raises(ValueError):
        registry.register(
            FakeProvider(
                "duplicate-source-provider",
                ("sentinel1_slc", "sentinel1_slc"),
            )
        )
