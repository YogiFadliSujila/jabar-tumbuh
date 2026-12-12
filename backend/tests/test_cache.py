"""Tests for cache backends and cache-key versioning."""

from starlette.requests import Request

from app.api.common import cache_key
from app.cache import MemoryCache


def make_request(path: str, query: str = "") -> Request:
    return Request(
        {
            "type": "http",
            "method": "GET",
            "path": path,
            "query_string": query.encode(),
            "headers": [],
        }
    )


def test_memory_cache_ttl_and_prefix() -> None:
    cache = MemoryCache()
    cache.set("v1:a:1", {"x": 1}, ttl_seconds=60)
    cache.set("v1:b:1", {"x": 2}, ttl_seconds=60)
    cache.set("v1:expired:1", {"x": 3}, ttl_seconds=0)

    assert cache.get("v1:a:1") == {"x": 1}
    assert cache.get("v1:expired:1") is None

    cache.delete_prefix("v1:a")
    assert cache.get("v1:a:1") is None
    assert cache.get("v1:b:1") == {"x": 2}


def test_cache_key_includes_version_and_sorted_query() -> None:
    request = make_request("/api/v1/x", "b=2&a=1")

    assert cache_key(request, 7) == "v1:/api/v1/x?a=1&b=2:7"
    assert cache_key(request, 8) != cache_key(request, 7)
