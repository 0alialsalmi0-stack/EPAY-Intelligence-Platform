
import hashlib
import ipaddress
import os
import socket
import tempfile
import uuid
from pathlib import Path
from urllib.parse import urljoin, urlparse

import httpx

from app.core.config import settings


CHUNK_SIZE = 1024 * 1024


class AssetDownloadError(RuntimeError):
    """Raised when a satellite asset cannot be downloaded safely."""


def _validate_public_https_url(url: str) -> str:
    parsed = urlparse(url)

    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username
        or parsed.password
    ):
        raise AssetDownloadError(
            "Asset URL must be a valid public HTTPS URL."
        )

    if parsed.port not in (None, 443):
        raise AssetDownloadError(
            "Only HTTPS connections on port 443 are allowed."
        )

    hostname = parsed.hostname

    try:
        addresses = {
            ipaddress.ip_address(hostname)
        }
    except ValueError:
        try:
            records = socket.getaddrinfo(
                hostname,
                443,
                type=socket.SOCK_STREAM,
            )
            addresses = {
                ipaddress.ip_address(record[4][0])
                for record in records
            }
        except OSError as exc:
            raise AssetDownloadError(
                "Could not resolve asset host."
            ) from exc

    if not addresses:
        raise AssetDownloadError(
            "Asset host has no valid IP address."
        )

    if any(not address.is_global for address in addresses):
        raise AssetDownloadError(
            "Private or non-public asset hosts are forbidden."
        )

    return url


def _asset_destination(asset_id: str) -> Path:
    try:
        normalized_id = str(uuid.UUID(asset_id))
    except (ValueError, TypeError, AttributeError) as exc:
        raise AssetDownloadError(
            "Invalid asset identifier."
        ) from exc

    root = Path(settings.ASSET_STORAGE_ROOT).resolve()
    destination_dir = (root / normalized_id[:2]).resolve()

    if root not in destination_dir.parents:
        raise AssetDownloadError(
            "Invalid asset storage destination."
        )

    destination_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    return destination_dir / f"{normalized_id}.bin"


def download_asset(
    asset_id: str,
    remote_url: str,
    client: httpx.Client | None = None,
) -> dict:
    """
    Download one remote asset into local storage.

    The function enforces HTTPS, public IP resolution,
    redirect limits, a maximum byte count, and SHA-256
    verification metadata.

    It writes to a temporary file and atomically moves
    the completed file into its final destination.
    """

    current_url = _validate_public_https_url(remote_url)

    destination = _asset_destination(asset_id)

    max_bytes = settings.ASSET_DOWNLOAD_MAX_BYTES
    max_redirects = settings.ASSET_DOWNLOAD_MAX_REDIRECTS

    own_client = client is None

    if own_client:
        client = httpx.Client(
            timeout=settings.ASSET_DOWNLOAD_TIMEOUT_SECONDS,
            follow_redirects=False,
        )

    temporary_path = None

    try:
        for redirect_number in range(max_redirects + 1):
            current_url = _validate_public_https_url(
                current_url
            )

            with client.stream(
                "GET",
                current_url,
                follow_redirects=False,
            ) as response:

                if response.status_code in (
                    301,
                    302,
                    303,
                    307,
                    308,
                ):
                    location = response.headers.get(
                        "location"
                    )

                    if not location:
                        raise AssetDownloadError(
                            "Redirect response has no location."
                        )

                    if redirect_number >= max_redirects:
                        raise AssetDownloadError(
                            "Maximum redirect count exceeded."
                        )

                    current_url = urljoin(
                        current_url,
                        location,
                    )

                    continue

                response.raise_for_status()

                content_length = response.headers.get(
                    "content-length"
                )

                if content_length:
                    try:
                        declared_size = int(content_length)
                    except ValueError as exc:
                        raise AssetDownloadError(
                            "Invalid Content-Length header."
                        ) from exc

                    if declared_size < 0 or declared_size > max_bytes:
                        raise AssetDownloadError(
                            "Asset exceeds the permitted size."
                        )

                digest = hashlib.sha256()
                total_bytes = 0

                with tempfile.NamedTemporaryFile(
                    mode="wb",
                    dir=destination.parent,
                    prefix=".epay-",
                    suffix=".part",
                    delete=False,
                ) as temporary_file:
                    temporary_path = Path(
                        temporary_file.name
                    )

                    for chunk in response.iter_bytes(
                        chunk_size=CHUNK_SIZE
                    ):
                        if not chunk:
                            continue

                        total_bytes += len(chunk)

                        if total_bytes > max_bytes:
                            raise AssetDownloadError(
                                "Asset exceeds the permitted size."
                            )

                        digest.update(chunk)
                        temporary_file.write(chunk)

                    temporary_file.flush()
                    os.fsync(temporary_file.fileno())

                os.replace(
                    temporary_path,
                    destination,
                )

                temporary_path = None

                return {
                    "storage_uri": destination.as_uri(),
                    "byte_size": total_bytes,
                    "checksum_sha256": digest.hexdigest(),
                }

        raise AssetDownloadError(
            "Asset download did not complete."
        )

    except AssetDownloadError:
        raise

    except (httpx.HTTPError, OSError) as exc:
        raise AssetDownloadError(
            f"Asset download failed: {exc}"
        ) from exc

    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)

        if own_client and client is not None:
            client.close()
