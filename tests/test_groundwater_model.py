
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base
from app.models.groundwater import GroundwaterAssessmentRecord


def test_groundwater_assessment_create_and_read():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    TestSession = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    try:
        with TestSession() as session:
            record = GroundwaterAssessmentRecord(
                area_name="Sana'a Basin",
                indicators=[
                    "geology",
                    "terrain",
                    "rainfall",
                ],
                assessment_level="exploratory",
                data_gaps=[
                    "No independent well inventory"
                ],
                limitations=[
                    "Satellite indicators cannot confirm well locations"
                ],
            )

            session.add(record)
            session.commit()

            saved = session.get(
                GroundwaterAssessmentRecord,
                record.assessment_id,
            )

            assert saved is not None
            assert saved.area_name == "Sana'a Basin"
            assert saved.assessment_level == "exploratory"
            assert saved.well_location_confirmed is False
            assert saved.water_depth_m is None
            assert saved.indicators == [
                "geology",
                "terrain",
                "rainfall",
            ]
            assert saved.created_at is not None

    finally:
        Base.metadata.drop_all(bind=engine)
        engine.dispose()
