"""Galura Jabar API client with pluggable transports.

The public portal sits behind Cloudflare and rejects the TLS fingerprint of
plain ``httpx`` clients. Local ingestion uses ``curl_cffi`` (an optional
development dependency) to impersonate a recent Chrome build; Render never
fetches Galura (ADR-008). See ADR-006 for the trade-off and rate-limit policy.
"""

from __future__ import annotations

import logging
import time
from typing import Any, Protocol

from app.core.config import get_settings

logger = logging.getLogger(__name__)

JsonObject = dict[str, Any]

BROWSER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "id-ID,id;q=0.9,en;q=0.8",
    "Referer": "https://galura.jabarprov.go.id/",
}


class GaluraError(RuntimeError):
    """Base error for Galura ingestion failures."""


class GaluraAPIError(GaluraError):
    """The API returned an unexpected response."""


class GaluraTransientError(GaluraError):
    """A retryable transport or server error."""


class HttpTransportError(GaluraError):
    """The transport failed before an HTTP response was available."""


class HttpResponse(Protocol):
    """Minimal response interface used by the client."""

    status_code: int
    text: str

    def json(self) -> Any: ...


class HttpSession(Protocol):
    """Minimal session interface; lets tests inject a fake transport."""

    def get(
        self,
        url: str,
        *,
        params: dict[str, int | str] | None = None,
        timeout: float,
    ) -> HttpResponse: ...


class CurlCffiSession:
    """Browser-impersonating transport; curl_cffi is a dev-only dependency."""

    def __init__(self) -> None:
        from curl_cffi import requests as curl_requests

        self._session = curl_requests.Session(impersonate="chrome")
        self._request_error = curl_requests.exceptions.RequestException

    def get(
        self,
        url: str,
        *,
        params: dict[str, int | str] | None = None,
        timeout: float,
    ) -> HttpResponse:
        try:
            return self._session.get(url, params=params, timeout=timeout)
        except self._request_error as exc:
            raise HttpTransportError(str(exc)) from exc


class HttpxSession:
    """Fallback transport; likely blocked by Cloudflare, but importable in prod."""

    def __init__(self, timeout_seconds: float = 30.0) -> None:
        import httpx

        self._httpx = httpx
        self._client = httpx.Client(
            timeout=timeout_seconds,
            follow_redirects=True,
            headers=BROWSER_HEADERS,
        )

    def get(
        self,
        url: str,
        *,
        params: dict[str, int | str] | None = None,
        timeout: float,
    ) -> HttpResponse:
        try:
            return self._client.get(url, params=params, timeout=timeout)
        except self._httpx.HTTPError as exc:
            raise HttpTransportError(str(exc)) from exc


def create_http_session() -> HttpSession:
    """Prefer curl_cffi; fall back to httpx when the dev dependency is absent."""
    try:
        return CurlCffiSession()
    except ImportError:
        logger.warning(
            "curl_cffi is not installed; falling back to httpx. "
            "Install backend/requirements-dev.txt for local ingestion (ADR-008)."
        )
        return HttpxSession()


class GaluraClient:
    """Fetch paginated Galura JSON endpoints with throttling and retries."""

    _RETRYABLE_STATUS = frozenset({429, 500, 502, 503, 504})

    def __init__(
        self,
        *,
        base_url: str | None = None,
        timeout_seconds: float | None = None,
        per_page: int | None = None,
        max_retries: int | None = None,
        min_interval_seconds: float | None = None,
        retry_backoff_seconds: float | None = None,
        retry_backoff_max_seconds: float | None = None,
        session: HttpSession | None = None,
    ) -> None:
        settings = get_settings()
        self._base_url = (base_url or settings.galura_base_url).rstrip("/")
        self._timeout = timeout_seconds or settings.galura_timeout_seconds
        self._per_page = per_page or settings.galura_per_page
        self._max_retries = max_retries or settings.galura_max_retries
        self._min_interval = (
            settings.galura_min_interval_seconds
            if min_interval_seconds is None
            else min_interval_seconds
        )
        self._backoff = (
            settings.galura_retry_backoff_seconds
            if retry_backoff_seconds is None
            else retry_backoff_seconds
        )
        self._backoff_max = (
            settings.galura_retry_backoff_max_seconds
            if retry_backoff_max_seconds is None
            else retry_backoff_max_seconds
        )
        if self._per_page < 1:
            raise ValueError("per_page must be >= 1")
        if self._max_retries < 1:
            raise ValueError("max_retries must be >= 1")
        self._session: HttpSession = session or create_http_session()
        self._last_request_at: float | None = None

    def fetch_page(self, api_url: str, page: int = 1) -> JsonObject:
        """Fetch one page and validate the Galura response envelope."""
        if page < 1:
            raise ValueError("page must be >= 1")

        url = self._resolve_url(api_url)
        response = self._get(url, {"page": page, "per_page": self._per_page})
        try:
            payload = response.json()
        except ValueError as exc:
            raise GaluraAPIError(f"Non-JSON response from {url}") from exc

        self._validate_envelope(payload, url)
        return payload

    def fetch_dataset(self, api_url: str) -> JsonObject:
        """Fetch every page plus the dataset-level metadata from page one."""
        first = self.fetch_page(api_url, page=1)
        pagination = first["pagination"]
        rows: list[JsonObject] = list(first["data"])
        total_page = int(pagination["total_page"])

        for page in range(2, total_page + 1):
            payload = self.fetch_page(api_url, page=page)
            rows.extend(payload["data"])

        expected = int(pagination["total_data"])
        if len(rows) != expected:
            raise GaluraAPIError(
                f"Row count mismatch for {api_url}: got {len(rows)}, expected {expected}"
            )
        return {
            "data": rows,
            "pagination": pagination,
            "metadata": first.get("metadata", []),
            "metadata_filter": first.get("metadata_filter", []),
        }

    def fetch_all(self, api_url: str) -> list[JsonObject]:
        """Fetch every page and verify the row count against ``total_data``."""
        result = self.fetch_dataset(api_url)
        return list(result["data"])

    def _resolve_url(self, api_url: str) -> str:
        if api_url.startswith(("http://", "https://")):
            return api_url
        return f"{self._base_url}/{api_url.lstrip('/')}"

    def _throttle(self) -> None:
        if self._min_interval <= 0:
            return
        now = time.monotonic()
        if self._last_request_at is not None:
            elapsed = now - self._last_request_at
            remaining = self._min_interval - elapsed
            if remaining > 0:
                time.sleep(remaining)
        self._last_request_at = time.monotonic()

    def _get(self, url: str, params: dict[str, int | str]) -> HttpResponse:
        last_error: Exception | None = None

        for attempt in range(1, self._max_retries + 1):
            self._throttle()
            try:
                response = self._session.get(url, params=params, timeout=self._timeout)
            except HttpTransportError as exc:
                last_error = exc
            else:
                if response.status_code == 200:
                    return response
                if response.status_code in self._RETRYABLE_STATUS:
                    last_error = GaluraTransientError(f"HTTP {response.status_code} from {url}")
                else:
                    raise GaluraAPIError(
                        f"HTTP {response.status_code} from {url}: {response.text[:200]}"
                    )

            if attempt < self._max_retries:
                delay = min(self._backoff * 2 ** (attempt - 1), self._backoff_max)
                logger.warning(
                    "Galura request failed (%s), retrying in %.1fs",
                    last_error,
                    delay,
                )
                time.sleep(delay)

        raise GaluraAPIError(
            f"Request to {url} failed after {self._max_retries} attempts"
        ) from last_error

    @staticmethod
    def _validate_envelope(payload: Any, url: str) -> None:
        if not isinstance(payload, dict):
            raise GaluraAPIError(f"Unexpected payload type from {url}")
        if str(payload.get("code")) != "200":
            raise GaluraAPIError(
                f"API error from {url}: code={payload.get('code')} message={payload.get('message')}"
            )
        if not isinstance(payload.get("data"), list):
            raise GaluraAPIError(f"Missing data list from {url}")
        pagination = payload.get("pagination")
        if not isinstance(pagination, dict):
            raise GaluraAPIError(f"Missing pagination from {url}")
        missing = {
            key
            for key in ("page", "per_page", "total_page", "total_data", "has_next")
            if key not in pagination
        }
        if missing:
            raise GaluraAPIError(f"Incomplete pagination from {url}: missing {sorted(missing)}")
