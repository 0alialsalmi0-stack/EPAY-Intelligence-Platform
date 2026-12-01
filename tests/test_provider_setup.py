
from app.modules.copernicus_stac_provider import (
    CopernicusSTACProvider,
)
from app.modules.provider_registry import ProviderRegistry
from app.modules.provider_setup import configure_default_providers


def test_default_setup_registers_copernicus():
    registry = ProviderRegistry()

    result = configure_default_providers(registry)

    assert result is registry
    assert "copernicus_stac" in registry.list_provider_ids()


def test_default_setup_registers_provider_only_once():
    registry = ProviderRegistry()

    configure_default_providers(registry)
    configure_default_providers(registry)

    assert registry.list_provider_ids() == (
        "copernicus_stac",
    )


def test_registered_provider_supports_sentinel2():
    registry = ProviderRegistry()

    configure_default_providers(registry)

    provider = registry.get_for_source("sentinel2_l2a")

    assert isinstance(provider, CopernicusSTACProvider)
    assert provider.provider_id == "copernicus_stac"


def test_registered_provider_supports_sentinel1_slc():
    registry = ProviderRegistry()

    configure_default_providers(registry)

    provider = registry.get_for_source("sentinel1_slc")

    assert isinstance(provider, CopernicusSTACProvider)
