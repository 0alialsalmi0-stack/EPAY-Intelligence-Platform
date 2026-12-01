
from app.modules.provider_contract import (
    ProviderSearchRequest,
    ProviderSearchResult,
)
from app.modules.provider_registry import (
    ProviderRegistry,
    provider_registry,
)


def search_provider(
    request: ProviderSearchRequest,
    registry: ProviderRegistry | None = None,
) -> ProviderSearchResult:
    """
    Execute a metadata search through the registered provider.

    This service searches metadata only.
    It does not download satellite assets.
    """

    target_registry = (
        registry
        if registry is not None
        else provider_registry
    )

    provider = target_registry.get_for_source(
        request.source_id
    )

    result = provider.search(request)

    if result.provider_id != provider.provider_id:
        raise ValueError(
            "Provider response identity does not match "
            "the registered provider."
        )

    if len(result.items) > request.max_items:
        raise ValueError(
            "Provider returned more items than requested."
        )

    if any(
        item.source_id != request.source_id
        for item in result.items
    ):
        raise ValueError(
            "Provider returned an item for an "
            "unexpected source."
        )

    return result

