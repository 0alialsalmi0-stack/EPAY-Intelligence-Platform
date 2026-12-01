
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import Boolean, DateTime, Float, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class GroundwaterAssessmentRecord(Base):
    __tablename__ = "groundwater_assessments"

    assessment_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4()),
    )

    area_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
    )

    indicators: Mapped[list] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )

    assessment_level: Mapped[str] = mapped_column(
        String(50),
        default="exploratory",
        nullable=False,
    )

    groundwater_potential: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    well_location_confirmed: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    water_depth_m: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    pumping_status: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    data_gaps: Mapped[list] = mapped_column(
        JSON,
        default=list,
        nullable=False,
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
