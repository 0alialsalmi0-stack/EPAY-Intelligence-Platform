
from datetime import date, datetime, timezone
from uuid import uuid4

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    Float,
    Index,
    Integer,
    JSON,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class AcquisitionJob(Base):
    __tablename__ = "acquisition_jobs"

    __table_args__ = (
        Index(
            "ix_acquisition_jobs_module",
            "module",
        ),
        Index(
            "ix_acquisition_jobs_status",
            "status",
        ),
        Index(
            "ix_acquisition_jobs_source",
            "source_id",
        ),
        CheckConstraint(
            "status IN "
            "('queued', 'running', 'succeeded', 'failed')",
            name="ck_acquisition_jobs_status",
        ),
        CheckConstraint(
            "result_count >= 0",
            name="ck_acquisition_jobs_result_count",
        ),
        CheckConstraint(
            "end_date >= start_date",
            name="ck_acquisition_jobs_date_range",
        ),
    )

    job_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4()),
    )

    module: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    source_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    end_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    bbox: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
    )

    cloud_cover_max: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    max_items: Mapped[int] = mapped_column(
        Integer,
        default=100,
        nullable=False,
    )

    target_crs: Mapped[str] = mapped_column(
        String(30),
        default="EPSG:4326",
        nullable=False,
    )

    metadata_only: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    purpose: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="queued",
        nullable=False,
    )

    result_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    error_message: Mapped[str | None] = mapped_column(
        String(2000),
        nullable=True,
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
