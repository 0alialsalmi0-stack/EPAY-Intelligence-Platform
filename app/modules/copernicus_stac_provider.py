
from datetime import datetime, time, timezone
from urllib.parse import urlparse

import httpx

from app.modules.provider_contract import (
    DataProvider,
    ProviderItem,
    ProviderSearchRequest,
    ProviderSearchResult,
)


class CopernicusSTACProvider(DataProvider):
    """
    Copernicus Data Space STAC metadata search adapter.

    Searches satellite metadata only.
    It does not download satellite assets.
    """

    DEFAULT_BASE_URL = (
        "https://stac.opensearch.dataspace.copernicus.eu/v1"
    )

    SOURCE_COLLECTIONS = {
        "sentinel1_slc": "sentinel-1-slc",
        "sentinel1_grd": "sentinel-1-grd",
        "sentinel2_l2a": "sentinel-2-l2a",
        "sentinel2_crop": "sentinel-2-l2a",
        "sentinel2_hazards": "sentinel-2-l2a",
    }

    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 30.0,
        client: httpx.Client | None = None,
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._client = client

    @property
    def provider_id(self) -> str:
        return "copernicus_stac"

    @property
    def supported_source_ids(self) -> tuple[str, ...]:
        return tuple(sorted(self.SOURCE_COLLECTIONS.keys()))

    def _get_collection(self, source_id: str) -> str:
        collection = self.SOURCE_COLLECTIONS.get(source_id)

        if collection is None:
            raise ValueError(
                f"Unsupported Copernicus source: {source_id}"
            )

        return collection

    def _validate_next_url(self, url: str) -> None:
        base = urlparse(self.base_url)
        target = urlparse(url)

        if (
            target.scheme != "https"
            or target.netloc != base.netloc
            or not target.path.startswith("/v1/")
        ):
            raise ValueError(
                "Invalid or untrusted STAC pagination URL."
            )

    @staticmethod
    def _format_datetime(value, end_of_day=False):
        if isinstance(value, datetime):
            if value.tzinfo is None:
                value = value.replace(tzinfo=timezone.utc)
            return value.astimezone(timezone.utc).isoformat()

        boundary = (
            time.max if end_of_day else time.min
        )

        value = datetime.combine(value, boundary)
        return value.replace(
            tzinfo=timezone.utc
        ).isoformat()

    @staticmethod
    def _parse_datetime(value):
        if not value:
            return None

        parsed = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

        if parsed.tzinfo is None:
            parsed = parsed.replace(
                tzinfo=timezone.utc
            )

        return parsed.astimezone(timezone.utc)

    def _normalize_item(
        self,
        feature: dict,
        source_id: str,
    ) -> ProviderItem:
        properties = feature.get("properties") or {}

        acquired_at = self._parse_datetime(
            properties.get("datetime")
        )

        if acquired_at is None:
            raise ValueError(
                "STAC item has no valid acquisition datetime."
            )

        assets = {}

        for name, asset in (
            feature.get("assets") or {}
        ).items():
            href = asset.get("href")

            if href:
                assets[name] = href

        bbox_value = feature.get("bbox")
        bbox = None

        if (
            isinstance(bbox_value, list)
            and len(bbox_value) == 4
        ):
            bbox = tuple(float(v) for v in bbox_value)

        return ProviderItem(
            item_id=str(feature["id"]),
            source_id=source_id,
            acquired_at=acquired_at,
            bbox=bbox,
            metadata={
                "collection": feature.get("collection"),
                "properties": properties,
            },
            assets=assets,
        )

    def search(
        self,
        request: ProviderSearchRequest,
    ) -> ProviderSearchResult:
        collection = self._get_collection(
            request.source_id
        )

        payload = {
            "collections": [collection],
            "bbox": list(request.bbox),
            "datetime": (
                f"{self._format_datetime(request.start_date)}/"
                f"{self._format_datetime(request.end_date, True)}"
            ),
            "limit": request.max_items,
        }

        if request.cloud_cover_max is not None:
            payload["query"] = {
                "eo:cloud_cover": {
                    "lte": request.cloud_cover_max
                }
            }

        if request.page_token:
            self._validate_next_url(request.page_token)

        client = self._client or httpx.Client(
            timeout=self.timeout
        )

        try:
            if request.page_token:
                response = client.get(
                    request.page_token
                )
            else:
                response = client.post(
                    f"{self.base_url}/search",
                    json=payload,
                )

            response.raise_for_status()
            data = response.json()

        finally:
            if self._client is None:
                client.close()

        features = data.get("features", [])
        items = []
        warnings = []

        for feature in features:
            try:
                items.append(
                    self._normalize_item(
                        feature,
                        request.source_id,
                    )
                )
            except (KeyError, TypeError, ValueError) as exc:
                warnings.append(
                    f"Skipped invalid STAC item: {exc}"
                )

        next_page_token = None

        for link in data.get("links", []):
            if link.get("rel") == "next":
                next_page_token = link.get("href")
                if next_page_token:
                    self._validate_next_url(
                        next_page_token
                    )
                break

        return ProviderSearchResult(
            provider_id=self.provider_id,
            items=tuple(items),
            next_page_token=next_page_token,
            warnings=tuple(warnings),
        )
