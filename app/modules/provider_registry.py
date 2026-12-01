
from app.modules.provider_contract import (
    DataProvider,
    ProviderNotConfiguredError,
)


class ProviderRegistry:
    """
    Central registry for configured data providers.

    The registry does not create provider connections.
    Providers must be explicitly instantiated and registered.
    """

    def __init__(self):
        self._providers: dict[str, DataProvider] = {}

    def register(self, provider: DataProvider) -> None:
        provider_id = provider.provider_id

        if not isinstance(provider_id, str) or not provider_id.strip():
            raise ValueError(
                "Provider ID must be a non-empty string."
            )

        if provider_id in self._providers:
            raise ValueError(
                f"Provider already registered: {provider_id}"
            )

        source_ids = provider.supported_source_ids

        if not source_ids:
            raise ValueError(
                "A provider must support at least one source."
            )

        if len(source_ids) != len(set(source_ids)):
            raise ValueError(
                "Provider source IDs must be unique."
            )

        if any(
            not isinstance(source_id, str) or not source_id.strip()
            for source_id in source_ids
        ):
            raise ValueError(
                "Provider source IDs must be non-empty strings."
            )

        self._providers[provider_id] = provider

    def get(self, provider_id: str) -> DataProvider:
        provider = self._providers.get(provider_id)

        if provider is None:
            raise ProviderNotConfiguredError(
                f"Provider is not configured: {provider_id}"
            )

        return provider

    def get_for_source(self, source_id: str) -> DataProvider:
        matches = [
            provider
            for provider in self._providers.values()
            if source_id in provider.supported_source_ids
        ]

        if not matches:
            raise ProviderNotConfiguredError(
                f"No configured provider supports source: {source_id}"
            )

        if len(matches) > 1:
            raise ValueError(
                f"Multiple providers support source: {source_id}"
            )

        return matches[0]

    def list_provider_ids(self) -> tuple[str, ...]:
        return tuple(sorted(self._providers.keys()))

    def has_source(self, source_id: str) -> bool:
        return any(
            source_id in provider.supported_source_ids
            for provider in self._providers.values()
        )


provider_registry = ProviderRegistry()
