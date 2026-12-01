
from datetime import date, datetime, timezone

from sqlalchemy import Date, DateTime, Float, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Evidence(Base):
    __tablename__ = "evidence_records"

    evidence_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    module: Mapped[str] = mapped_column(
        String(100),
        index=True,
        nullable=False,
    )

    source_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    product_name: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    source_url: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True,
    )

    data_status: Mapped[str] = mapped_column(
        String(50),
        default="planned",
        nullable=False,
    )

    acquisition_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    period_start: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    period_end: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    temporal_resolution: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    spatial_resolution_m: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    spatial_coverage: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    coordinate_reference_system: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    processing_method: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    processing_version: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    processing_parameters: Mapped[dict] = mapped_column(
        JSON,
        default=dict,
        nullable=False,
    )

    quality_flags: Mapped[list] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )

    uncertainty_value: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    uncertainty_unit: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    uncertainty_description: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True,
    )

    validation_status: Mapped[str] = mapped_column(
        String(50),
        default="exploratory",
        nullable=False,
    )

    confidence_score: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    confidence_basis: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True,
    )

    limitations: Mapped[list] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )

    lineage: Mapped[list] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )

    citations: Mapped[list] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )

    notes: Mapped[str | None] = mapped_column(
        String(2000),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
