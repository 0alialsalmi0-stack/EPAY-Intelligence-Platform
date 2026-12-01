from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class AcquiredAsset(Base):
    """
    Tracks one remote satellite asset associated with an
    EPAY acquisition job.

    This model records metadata and download lifecycle.
    It does not download or process files.
    """

    __tablename__ = "acquired_assets"

    __table_args__ = (
        Index(
            "ix_acquired_assets_job",
            "job_id",
        ),
        Index(
            "ix_acquired_assets_status",
            "status",
        ),
        Index(
            "ix_acquired_assets_item",
            "item_id",
        ),
        UniqueConstraint(
            "job_id",
            "item_id",
            "asset_key",
            name="uq_acquired_asset_job_item_key",
        ),
        CheckConstraint(
            "status IN "
            "('discovered', 'queued', 'downloading', "
            "'downloaded', 'failed', 'skipped')",
            name="ck_acquired_assets_status",
        ),
        CheckConstraint(
            "byte_size IS NULL OR byte_size >= 0",
            name="ck_acquired_assets_byte_size",
        ),
    )

    asset_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4()),
    )

    job_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey(
            "acquisition_jobs.job_id",
            ondelete="CASCADE",
        ),
        nullable=False,
    )

    provider_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    source_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    item_id: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    asset_key: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    remote_url: Mapped[str] = mapped_column(
        String(2000),
        nullable=False,
    )

    media_type: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="discovered",
        nullable=False,
    )

    storage_uri: Mapped[str | None] = mapped_column(
        String(2000),
        nullable=True,
    )

    byte_size: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    checksum_sha256: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
    )

    error_message: Mapped[str | None] = mapped_column(
        String(2000),
        nullable=True,
    )

    discovered_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    download_started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    downloaded_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
