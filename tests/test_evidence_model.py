
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base
from app.models.evidence import Evidence


def test_evidence_model_create_and_read():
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

    with TestSession() as session:
        record = Evidence(
            evidence_id="test-evidence-001",
            module="groundwater",
            source_name="Sentinel-1",
            product_name="SLC",
            data_status="planned",
            validation_status="exploratory",
            processing_parameters={"method": "test"},
            quality_flags=["test_flag"],
            limitations=["No field validation"],
            lineage=["Sentinel-1"],
            citations=["Test reference"],
        )

        session.add(record)
        session.commit()

        saved = session.get(
            Evidence,
            "test-evidence-001",
        )

        assert saved is not None
        assert saved.module == "groundwater"
        assert saved.source_name == "Sentinel-1"
        assert saved.processing_parameters == {"method": "test"}
        assert saved.quality_flags == ["test_flag"]
        assert saved.created_at is not None

    Base.metadata.drop_all(bind=engine)
    engine.dispose()
