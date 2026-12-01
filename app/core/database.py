
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings


database_url = settings.DATABASE_URL

connect_args = {}

if database_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

    if database_url.startswith("sqlite:///"):
        database_path = database_url.replace(
            "sqlite:///",
            "",
            1,
        )
        Path(database_path).parent.mkdir(
            parents=True,
            exist_ok=True,
        )


engine = create_engine(
    database_url,
    connect_args=connect_args,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def init_db():
    from app.models.acquisition import AcquisitionJob
    from app.models.acquired_asset import AcquiredAsset
    from app.models.evidence import Evidence
    from app.models.groundwater import GroundwaterAssessmentRecord
    from app.models.lineage import ProcessingRun

    Base.metadata.create_all(bind=engine)
