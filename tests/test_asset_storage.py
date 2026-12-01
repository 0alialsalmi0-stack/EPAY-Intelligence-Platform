
import hashlib
import uuid

import httpx
import pytest

from app.modules import asset_storage


@pytest.fixture
def public_dns(monkeypatch):
    def fake_getaddrinfo(*args, **kwargs):
        return [
            (
                2,
                1,
                6,
                "",
                ("93.184.216.34", 443),
            )
        ]

    monkeypatch.setattr(
        asset_storage.socket,
        "getaddrinfo",
        fake_getaddrinfo,
    )


@pytest.fixture
def storage_root(tmp_path, monkeypatch):
    monkeypatch.setattr(
        asset_storage.settings,
        "ASSET_STORAGE_ROOT",
        str(tmp_path / "assets"),
    )
    return tmp_path / "assets"


def test_rejects_non_https_url():
    with pytest.raises(
        asset_storage.AssetDownloadError
    ):
        asset_storage._validate_public_https_url(
            "http://example.com/file.tif"
        )


def test_rejects_private_ip_url():
    with pytest.raises(
        asset_storage.AssetDownloadError
    ):
        asset_storage._validate_public_https_url(
            "https://127.0.0.1/file.tif"
        )


def test_rejects_private_dns_result(monkeypatch):
    def private_dns(*args, **kwargs):
        return [
            (
                2,
                1,
                6,
                "",
                ("192.168.1.10", 443),
            )
        ]

    monkeypatch.setattr(
        asset_storage.socket,
        "getaddrinfo",
        private_dns,
    )

    with pytest.raises(
        asset_storage.AssetDownloadError
    ):
        asset_storage._validate_public_https_url(
            "https://example.com/file.tif"
        )


def test_successful_download(
    public_dns,
    storage_root,
):
    content = b"EPAY satellite test data"
    asset_id = str(uuid.uuid4())

    def handler(request):
        return httpx.Response(
            200,
            content=content,
            headers={
                "content-length": str(len(content))
            },
        )

    client = httpx.Client(
        transport=httpx.MockTransport(handler)
    )

    try:
        result = asset_storage.download_asset(
            asset_id,
            "https://example.com/file.tif",
            client=client,
        )
    finally:
        client.close()

    assert result["byte_size"] == len(content)
    assert result["checksum_sha256"] == hashlib.sha256(
        content
    ).hexdigest()

    saved_path = (
        storage_root
        / asset_id[:2]
        / f"{asset_id}.bin"
    )

    assert saved_path.exists()
    assert saved_path.read_bytes() == content


def test_rejects_download_larger_than_limit(
    public_dns,
    storage_root,
    monkeypatch,
):
    monkeypatch.setattr(
        asset_storage.settings,
        "ASSET_DOWNLOAD_MAX_BYTES",
        5,
    )

    def handler(request):
        return httpx.Response(
            200,
            content=b"123456789",
        )

    client = httpx.Client(
        transport=httpx.MockTransport(handler)
    )

    try:
        with pytest.raises(
            asset_storage.AssetDownloadError
        ):
            asset_storage.download_asset(
                str(uuid.uuid4()),
                "https://example.com/file.tif",
                client=client,
            )
    finally:
        client.close()

    assert list(storage_root.rglob("*.bin")) == []


def test_rejects_redirect_to_http(
    public_dns,
    storage_root,
):
    def handler(request):
        return httpx.Response(
            302,
            headers={
                "location": "http://127.0.0.1/private"
            },
        )

    client = httpx.Client(
        transport=httpx.MockTransport(handler)
    )

    try:
        with pytest.raises(
            asset_storage.AssetDownloadError
        ):
            asset_storage.download_asset(
                str(uuid.uuid4()),
                "https://example.com/file.tif",
                client=client,
            )
    finally:
        client.close()


def test_rejects_invalid_asset_id():
    with pytest.raises(
        asset_storage.AssetDownloadError
    ):
        asset_storage._asset_destination(
            "../../unsafe"
        )
