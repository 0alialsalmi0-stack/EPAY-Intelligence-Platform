
from app.modules.copernicus_stac_provider import (
    CopernicusSTACProvider,
)
from app.modules.provider_registry import (
    ProviderRegistry,
    provider_registry,
)


def configure_default_providers(
    registry: ProviderRegistry | None = None,
) -> ProviderRegistry:
    """
    Register the default EPAY data providers.

    Registration does not establish a remote connection.
    """

    target_registry = registry or provider_registry

    if "copernicus_stac" not in target_registry.list_provider_ids():
        target_registry.register(
            CopernicusSTACProvider()
        )

    return target_registry
