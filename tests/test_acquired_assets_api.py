
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app


@pytest.fixture
def client(monkeypatch):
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

    monkeypatch.setattr(
        "app.main.init_db",
        lambda: None,
    )

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def make_job_payload():
    return {
        "module": "groundwater",
        "source_id": "sentinel1_slc",
        "start_date": "2025-01-01",
        "end_date": "2025-01-31",
        "bbox": [44.0, 15.0, 45.0, 16.0],
        "purpose": "Test satellite asset lifecycle",
        "metadata_only": True,
    }


def make_asset_payload():
    return {
        "provider_id": "copernicus_stac",
        "source_id": "sentinel1_slc",
        "item_id": "S1A_TEST_001",
        "asset_key": "measurement",
        "remote_url": "https://example.com/data.tif",
        "media_type": "image/tiff",
    }


def create_running_job(client):
    response = client.post(
        "/api/v1/acquisition/jobs",
        json=make_job_payload(),
    )

    assert response.status_code == 201, response.text

    job_id = response.json()["job_id"]

    running = client.patch(
        f"/api/v1/acquisition/jobs/{job_id}/status",
        json={"status": "running"},
    )

    assert running.status_code == 200

    return job_id


def create_asset(client, job_id, payload=None):
    return client.post(
        f"/api/v1/acquisition/jobs/{job_id}/assets",
        json=payload or make_asset_payload(),
    )


def test_register_asset_successfully(client):
    job_id = create_running_job(client)

    response = create_asset(client, job_id)

    assert response.status_code == 201

    data = response.json()

    assert data["job_id"] == job_id
    assert data["provider_id"] == "copernicus_stac"
    assert data["source_id"] == "sentinel1_slc"
    assert data["item_id"] == "S1A_TEST_001"
    assert data["asset_key"] == "measurement"
    assert data["status"] == "discovered"


def test_duplicate_asset_is_not_registered_twice(client):
    job_id = create_running_job(client)

    first = create_asset(client, job_id)
    second = create_asset(client, job_id)

    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["asset_id"] == second.json()["asset_id"]

    assets = client.get(
        f"/api/v1/acquisition/jobs/{job_id}/assets"
    )

    assert assets.status_code == 200
    assert len(assets.json()) == 1


def test_asset_source_must_match_job_source(client):
    job_id = create_running_job(client)

    payload = make_asset_payload()
    payload["source_id"] = "sentinel1_grd"

    response = create_asset(
        client,
        job_id,
        payload,
    )

    assert response.status_code == 409
    assert "does not match" in response.json()["detail"]


def test_assets_can_only_be_registered_for_running_jobs(client):
    response = client.post(
        "/api/v1/acquisition/jobs",
        json=make_job_payload(),
    )

    assert response.status_code == 201

    job_id = response.json()["job_id"]

    asset_response = create_asset(client, job_id)

    assert asset_response.status_code == 409
    assert "running jobs" in asset_response.json()["detail"]


def test_remote_url_must_use_https(client):
    job_id = create_running_job(client)

    payload = make_asset_payload()
    payload["remote_url"] = "http://example.com/data.tif"

    response = create_asset(
        client,
        job_id,
        payload,
    )

    assert response.status_code == 422


def test_list_and_get_asset(client):
    job_id = create_running_job(client)

    created = create_asset(client, job_id)
    assert created.status_code == 201

    asset_id = created.json()["asset_id"]

    listing = client.get(
        f"/api/v1/acquisition/jobs/{job_id}/assets"
    )

    assert listing.status_code == 200
    assert len(listing.json()) == 1

    details = client.get(
        f"/api/v1/acquisition/assets/{asset_id}"
    )

    assert details.status_code == 200
    assert details.json()["asset_id"] == asset_id


def test_asset_can_complete_download_lifecycle(client):
    job_id = create_running_job(client)

    created = create_asset(client, job_id)
    asset_id = created.json()["asset_id"]

    queued = client.patch(
        f"/api/v1/acquisition/assets/{asset_id}/status",
        json={"status": "queued"},
    )

    assert queued.status_code == 200
    assert queued.json()["status"] == "queued"

    downloading = client.patch(
        f"/api/v1/acquisition/assets/{asset_id}/status",
        json={"status": "downloading"},
    )

    assert downloading.status_code == 200
    assert downloading.json()["status"] == "downloading"
    assert downloading.json()["download_started_at"] is not None

    downloaded = client.patch(
        f"/api/v1/acquisition/assets/{asset_id}/status",
        json={
            "status": "downloaded",
            "storage_uri": "file:///epay/assets/test.tif",
            "byte_size": 1024,
            "checksum_sha256": "a" * 64,
        },
    )

    assert downloaded.status_code == 200

    data = downloaded.json()

    assert data["status"] == "downloaded"
    assert data["storage_uri"] == "file:///epay/assets/test.tif"
    assert data["byte_size"] == 1024
    assert data["checksum_sha256"] == "a" * 64
    assert data["downloaded_at"] is not None


def test_asset_can_be_marked_failed(client):
    job_id = create_running_job(client)

    created = create_asset(client, job_id)
    asset_id = created.json()["asset_id"]

    client.patch(
        f"/api/v1/acquisition/assets/{asset_id}/status",
        json={"status": "queued"},
    )

    client.patch(
        f"/api/v1/acquisition/assets/{asset_id}/status",
        json={"status": "downloading"},
    )

    failed = client.patch(
        f"/api/v1/acquisition/assets/{asset_id}/status",
        json={
            "status": "failed",
            "error_message": "Remote server unavailable.",
        },
    )

    assert failed.status_code == 200
    assert failed.json()["status"] == "failed"
    assert failed.json()["error_message"] == (
        "Remote server unavailable."
    )


def test_invalid_asset_transition_returns_conflict(client):
    job_id = create_running_job(client)

    created = create_asset(client, job_id)
    asset_id = created.json()["asset_id"]

    response = client.patch(
        f"/api/v1/acquisition/assets/{asset_id}/status",
        json={"status": "downloaded"},
    )

    assert response.status_code == 422


def test_downloaded_asset_cannot_change_status_again(client):
    job_id = create_running_job(client)

    created = create_asset(client, job_id)
    asset_id = created.json()["asset_id"]

    client.patch(
        f"/api/v1/acquisition/assets/{asset_id}/status",
        json={"status": "queued"},
    )

    client.patch(
        f"/api/v1/acquisition/assets/{asset_id}/status",
        json={"status": "downloading"},
    )

    completed = client.patch(
        f"/api/v1/acquisition/assets/{asset_id}/status",
        json={
            "status": "downloaded",
            "storage_uri": "file:///epay/assets/test.tif",
            "byte_size": 1024,
        },
    )

    assert completed.status_code == 200

    second_update = client.patch(
        f"/api/v1/acquisition/assets/{asset_id}/status",
        json={
            "status": "failed",
            "error_message": "Late failure.",
        },
    )

    assert second_update.status_code == 409


def test_downloaded_status_requires_storage_metadata(client):
    job_id = create_running_job(client)

    created = create_asset(client, job_id)
    asset_id = created.json()["asset_id"]

    client.patch(
        f"/api/v1/acquisition/assets/{asset_id}/status",
        json={"status": "queued"},
    )

    client.patch(
        f"/api/v1/acquisition/assets/{asset_id}/status",
        json={"status": "downloading"},
    )

    response = client.patch(
        f"/api/v1/acquisition/assets/{asset_id}/status",
        json={"status": "downloaded"},
    )

    assert response.status_code == 422


def test_failed_status_requires_error_message(client):
    job_id = create_running_job(client)

    created = create_asset(client, job_id)
    asset_id = created.json()["asset_id"]

    client.patch(
        f"/api/v1/acquisition/assets/{asset_id}/status",
        json={"status": "queued"},
    )

    client.patch(
        f"/api/v1/acquisition/assets/{asset_id}/status",
        json={"status": "downloading"},
    )

    response = client.patch(
        f"/api/v1/acquisition/assets/{asset_id}/status",
        json={"status": "failed"},
    )

    assert response.status_code == 422


def test_unknown_asset_returns_404(client):
    response = client.get(
        "/api/v1/acquisition/assets/unknown-asset"
    )

    assert response.status_code == 404
