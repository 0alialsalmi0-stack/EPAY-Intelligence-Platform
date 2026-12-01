
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any


@dataclass(frozen=True)
class ProviderSearchRequest:
    """Standard search request shared by all data providers."""

    source_id: str
    start_date: date
    end_date: date

    # WGS84: west, south, east, north
    bbox: tuple[float, float, float, float]

    cloud_cover_max: float | None = None
    max_items: int = 100
    page_token: str | None = None

    def __post_init__(self):
        if not self.source_id.strip():
            raise ValueError("source_id cannot be empty.")

        if self.end_date < self.start_date:
            raise ValueError(
                "end_date must be on or after start_date."
            )

        if len(self.bbox) != 4:
            raise ValueError(
                "bbox must contain west, south, east, north."
            )

        west, south, east, north = self.bbox

        if not (-180 <= west <= 180):
            raise ValueError("Invalid western longitude.")

        if not (-180 <= east <= 180):
            raise ValueError("Invalid eastern longitude.")

        if not (-90 <= south <= 90):
            raise ValueError("Invalid southern latitude.")

        if not (-90 <= north <= 90):
            raise ValueError("Invalid northern latitude.")

        if west >= east or south >= north:
            raise ValueError("Invalid bounding box order.")

        if not 1 <= self.max_items <= 500:
            raise ValueError(
                "max_items must be between 1 and 500."
            )

        if self.cloud_cover_max is not None:
            if not 0 <= self.cloud_cover_max <= 100:
                raise ValueError(
                    "cloud_cover_max must be between 0 and 100."
                )


@dataclass(frozen=True)
class ProviderItem:
    """Metadata for one discovered remote data item."""

    item_id: str
    source_id: str
    acquired_at: datetime
    bbox: tuple[float, float, float, float] | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    assets: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class ProviderSearchResult:
    """Standardized response returned by a provider adapter."""

    provider_id: str
    items: tuple[ProviderItem, ...]
    next_page_token: str | None = None
    warnings: tuple[str, ...] = ()


class ProviderNotConfiguredError(RuntimeError):
    """Raised when a provider has no active configuration."""


class DataProvider(ABC):
    """
    Interface for future satellite and geospatial data providers.

    Implementations must handle provider-specific authentication,
    search requests, pagination, and response normalization.

    This contract does not perform network requests or downloads.
    """

    @property
    @abstractmethod
    def provider_id(self) -> str:
        """Unique provider identifier."""

    @property
    @abstractmethod
    def supported_source_ids(self) -> tuple[str, ...]:
        """Catalog source IDs supported by this provider."""

    @abstractmethod
    def search(
        self,
        request: ProviderSearchRequest,
    ) -> ProviderSearchResult:
        """
        Search provider metadata and return normalized items.

        Implementations must not download asset files in this method.
        """
