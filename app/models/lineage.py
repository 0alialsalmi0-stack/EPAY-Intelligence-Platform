
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import DateTime, Index, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class ProcessingRun(Base):
    __tablename__ = "processing_runs"

    __table_args__ = (
        Index("ix_processing_runs_module", "module"),
        Index(
            "ix_processing_runs_execution_status",
            "execution_status",
        ),
    )

    run_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4()),
    )

    module: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    operation: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    algorithm_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    algorithm_version: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    input_evidence_ids: Mapped[list] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )

    output_evidence_ids: Mapped[list] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )

    parameters: Mapped[dict] = mapped_column(
        JSON,
        default=dict,
        nullable=False,
    )

    execution_status: Mapped[str] = mapped_column(
        String(30),
        default="planned",
        nullable=False,
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    failure_reason: Mapped[str | None] = mapped_column(
        String(2000),
        nullable=True,
    )

    limitations: Mapped[list] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
