
import httpx

from fastapi import APIRouter, HTTPException, status

from app.modules.provider_contract import (
    ProviderNotConfiguredError,
    ProviderSearchRequest,
)
from app.modules.provider_service import search_provider
from app.schemas.provider_search import (
    ProviderSearchItemSchema,
    ProviderSearchRequestSchema,
    ProviderSearchResponseSchema,
)


router = APIRouter(
    prefix="/provider-search",
    tags=["Satellite Provider Search"],
)


@router.post(
    "/",
    response_model=ProviderSearchResponseSchema,
)
def search_satellite_metadata(
    request: ProviderSearchRequestSchema,
):
    """
    Search satellite metadata through the configured provider.

    This endpoint does not download satellite assets.
    """

    try:
        provider_request = ProviderSearchRequest(
            source_id=request.source_id,
            start_date=request.start_date,
            end_date=request.end_date,
            bbox=tuple(request.bbox),
            cloud_cover_max=request.cloud_cover_max,
            max_items=request.max_items,
        )

        result = search_provider(provider_request)

    except ProviderNotConfiguredError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Satellite metadata provider request failed.",
        ) from exc

    items = [
        ProviderSearchItemSchema(
            item_id=item.item_id,
            source_id=item.source_id,
            acquired_at=item.acquired_at,
            bbox=(
                list(item.bbox)
                if item.bbox is not None
                else None
            ),
            metadata=item.metadata,
            assets=item.assets,
        )
        for item in result.items
    ]

    return ProviderSearchResponseSchema(
        provider_id=result.provider_id,
        items=items,
        next_page_token=result.next_page_token,
        warnings=list(result.warnings),
    )
