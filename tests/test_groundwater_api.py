
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import Base, get_db
from app.models.groundwater import GroundwaterAssessmentRecord


@pytest.fixture
def test_environment():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as client:
            yield client, TestingSessionLocal
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_health_endpoint(test_environment):
    client, _ = test_environment

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_groundwater_module_status(test_environment):
    client, _ = test_environment

    response = client.get("/api/v1/groundwater/")

    assert response.status_code == 200

    data = response.json()

    assert data["module"] == "EPAY Groundwater Intelligence"
    assert data["status"] == "development"


def test_groundwater_assessment_is_saved(test_environment):
    client, TestingSessionLocal = test_environment

    payload = {
        "area_name": "Sana'a Basin",
        "indicators": [
            "geology",
            "terrain",
            "rainfall",
        ],
        "assessment_level": "exploratory",
        "data_gaps": [
            "No independent well inventory available"
        ],
        "limitations": [
            "Satellite indicators do not confirm well locations"
        ],
    }

    response = client.post(
        "/api/v1/groundwater/assess",
        json=payload,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "saved"
    assert data["assessment"]["area_name"] == "Sana'a Basin"
    assert data["assessment_id"] is not None
    assert data["created_at"] is not None

    with TestingSessionLocal() as db:
        statement = select(GroundwaterAssessmentRecord).where(
            GroundwaterAssessmentRecord.assessment_id
            == data["assessment_id"]
        )

        saved_record = db.scalars(statement).first()

        assert saved_record is not None
        assert saved_record.area_name == "Sana'a Basin"
        assert saved_record.well_location_confirmed is False
        assert saved_record.water_depth_m is None
        assert saved_record.assessment_level == "exploratory"

def test_list_groundwater_assessments(test_environment):
    client, _ = test_environment

    client.post(
        "/api/v1/groundwater/assess",
        json={
            "area_name": "Sana'a Basin",
            "indicators": ["geology", "terrain"],
        },
    )

    response = client.get(
        "/api/v1/groundwater/assessments"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["assessments"][0]["area_name"] == "Sana'a Basin"


def test_filter_groundwater_assessments_by_area(test_environment):
    client, _ = test_environment

    client.post(
        "/api/v1/groundwater/assess",
        json={
            "area_name": "Sana'a Basin",
            "indicators": ["geology"],
        },
    )

    client.post(
        "/api/v1/groundwater/assess",
        json={
            "area_name": "Amanat Al Asimah",
            "indicators": ["terrain"],
        },
    )

    response = client.get(
        "/api/v1/groundwater/assessments",
        params={"area_name": "Sana'a Basin"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["assessments"][0]["area_name"] == "Sana'a Basin"

def test_get_groundwater_assessment_by_id(test_environment):
    client, _ = test_environment

    create_response = client.post(
        "/api/v1/groundwater/assess",
        json={
            "area_name": "Sana'a Basin",
            "indicators": ["geology", "terrain"],
        },
    )

    assert create_response.status_code == 200

    assessment_id = create_response.json()["assessment_id"]

    response = client.get(
        f"/api/v1/groundwater/assessments/{assessment_id}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["assessment_id"] == assessment_id
    assert data["area_name"] == "Sana'a Basin"
    assert data["assessment_level"] == "exploratory"


def test_get_nonexistent_groundwater_assessment_returns_404(
    test_environment,
):
    client, _ = test_environment

    response = client.get(
        "/api/v1/groundwater/assessments/nonexistent-id"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == (
        "Groundwater assessment not found"
    )
