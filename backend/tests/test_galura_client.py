"""Unit tests for the Galura client (no network access)."""

from typing import Any

import pytest

from app.ingestion import galura
from app.ingestion.galura import GaluraAPIError, GaluraClient, HttpTransportError


class FakeResponse:
    def __init__(self, status_code: int, payload: dict[str, Any] | None = None) -> None:
        self.status_code = status_code
        self._payload = payload
        self.text = "" if payload is None else str(payload)

    def json(self) -> Any:
        if self._payload is None:
            raise ValueError("not json")
        return self._payload


class FakeSession:
    def __init__(self, responses: list[FakeResponse]) -> None:
        self._responses = responses
        self.calls: list[dict[str, Any]] = []

    def get(
        self,
        url: str,
        *,
        params: dict[str, int | str] | None = None,
        timeout: float,
    ) -> FakeResponse:
        self.calls.append({"url": url, "params": params, "timeout": timeout})
        if not self._responses:
            raise AssertionError("unexpected request")
        return self._responses.pop(0)


class FlakySession:
    def __init__(self) -> None:
        self.calls = 0

    def get(
        self,
        url: str,
        *,
        params: dict[str, int | str] | None = None,
        timeout: float,
    ) -> FakeResponse:
        self.calls += 1
        if self.calls == 1:
            raise HttpTransportError("connection reset")
        return FakeResponse(200, make_payload([{"id": 1}]))


def make_payload(
    rows: list[dict[str, Any]],
    *,
    page: int = 1,
    per_page: int = 100,
    total_page: int = 1,
    total_data: int | None = None,
    has_next: bool = False,
) -> dict[str, Any]:
    return {
        "code": 200,
        "message": "Success",
        "data": rows,
        "error": None,
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total_page": total_page,
            "total_data": len(rows) if total_data is None else total_data,
            "has_next": has_next,
            "has_previous": page > 1,
        },
    }


def make_client(session: FakeSession, **overrides: Any) -> GaluraClient:
    options: dict[str, Any] = {
        "base_url": "https://example.test/api",
        "timeout_seconds": 5,
        "per_page": 100,
        "max_retries": 1,
        "min_interval_seconds": 0,
        "retry_backoff_seconds": 0,
        "retry_backoff_max_seconds": 0,
        "session": session,
    }
    options.update(overrides)
    return GaluraClient(**options)


def test_fetch_all_follows_pagination_and_checks_total() -> None:
    session = FakeSession(
        [
            FakeResponse(200, make_payload([{"id": 1}], page=1, total_page=2, total_data=2)),
            FakeResponse(
                200,
                make_payload(
                    [{"id": 2}],
                    page=2,
                    total_page=2,
                    total_data=2,
                    has_next=False,
                ),
            ),
        ]
    )
    client = make_client(session)

    rows = client.fetch_all("dataset-slug")

    assert rows == [{"id": 1}, {"id": 2}]
    assert [call["params"]["page"] for call in session.calls] == [1, 2]
    assert all(call["params"]["per_page"] == 100 for call in session.calls)


def test_fetch_dataset_returns_columns_and_filters() -> None:
    payload = make_payload([{"id": 1}])
    payload["metadata"] = ["id", "tahun"]
    payload["metadata_filter"] = [{"key": "tahun", "type": "select", "value": ["2024"]}]
    session = FakeSession([FakeResponse(200, payload)])
    client = make_client(session)

    result = client.fetch_dataset("dataset-slug")

    assert result["data"] == [{"id": 1}]
    assert result["metadata"] == ["id", "tahun"]
    assert result["metadata_filter"][0]["key"] == "tahun"


def test_fetch_all_stops_on_single_page() -> None:
    session = FakeSession([FakeResponse(200, make_payload([{"id": 1}]))])
    client = make_client(session, per_page=5)

    assert client.fetch_all("dataset-slug") == [{"id": 1}]
    assert session.calls[0]["params"] == {"page": 1, "per_page": 5}


def test_fetch_all_rejects_row_count_mismatch() -> None:
    session = FakeSession([FakeResponse(200, make_payload([{"id": 1}], total_data=2))])
    client = make_client(session)

    with pytest.raises(GaluraAPIError, match="Row count mismatch"):
        client.fetch_all("dataset-slug")


def test_envelope_error_is_not_retried() -> None:
    session = FakeSession([FakeResponse(200, {"code": 500, "message": "boom", "data": []})])
    client = make_client(session, max_retries=3)

    with pytest.raises(GaluraAPIError, match="code=500"):
        client.fetch_page("dataset-slug")


def test_forbidden_response_is_not_retried() -> None:
    session = FakeSession([FakeResponse(403)])
    client = make_client(session, max_retries=3)

    with pytest.raises(GaluraAPIError, match="HTTP 403"):
        client.fetch_page("dataset-slug")
    assert len(session.calls) == 1


def test_transient_error_is_retried() -> None:
    session = FakeSession(
        [
            FakeResponse(503),
            FakeResponse(200, make_payload([{"id": 1}])),
        ]
    )
    client = make_client(session, max_retries=2)

    payload = client.fetch_page("dataset-slug")

    assert payload["data"] == [{"id": 1}]
    assert len(session.calls) == 2


def test_transport_error_is_retried() -> None:
    session = FlakySession()
    client = make_client(session, max_retries=2)

    payload = client.fetch_page("dataset-slug")

    assert payload["data"] == [{"id": 1}]
    assert session.calls == 2


def test_create_session_falls_back_to_httpx(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail() -> None:
        raise ImportError("curl_cffi unavailable")

    monkeypatch.setattr(galura, "CurlCffiSession", fail)

    assert isinstance(galura.create_http_session(), galura.HttpxSession)


def test_invalid_page_rejected() -> None:
    client = make_client(FakeSession([]))

    with pytest.raises(ValueError, match="page"):
        client.fetch_page("dataset-slug", page=0)
