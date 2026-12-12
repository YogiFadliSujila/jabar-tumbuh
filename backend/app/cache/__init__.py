"""Cache backends."""

from __future__ import annotations

import json
import logging
import threading
import time
from abc import ABC, abstractmethod
from functools import lru_cache
from typing import Any

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class CacheBackend(ABC):
    @abstractmethod
    def get(self, key: str) -> Any | None: ...

    @abstractmethod
    def set(self, key: str, value: Any, ttl_seconds: int) -> None: ...

    @abstractmethod
    def delete_prefix(self, prefix: str) -> None: ...


class MemoryCache(CacheBackend):
    def __init__(self, default_ttl: int = 86400) -> None:
        self._default_ttl = default_ttl
        self._data: dict[str, tuple[float, Any]] = {}
        self._lock = threading.Lock()

    def get(self, key: str) -> Any | None:
        with self._lock:
            entry = self._data.get(key)
            if entry is None:
                return None
            expires_at, value = entry
            if expires_at <= time.monotonic():
                self._data.pop(key, None)
                return None
            return value

    def set(self, key: str, value: Any, ttl_seconds: int) -> None:
        with self._lock:
            self._data[key] = (time.monotonic() + ttl_seconds, value)

    def delete_prefix(self, prefix: str) -> None:
        with self._lock:
            for key in [key for key in self._data if key.startswith(prefix)]:
                self._data.pop(key, None)

    def clear(self) -> None:
        with self._lock:
            self._data.clear()


class RedisCache(CacheBackend):
    def __init__(self, url: str, default_ttl: int = 86400) -> None:
        import redis

        self._client = redis.Redis.from_url(url)
        self._client.ping()
        self._default_ttl = default_ttl

    def get(self, key: str) -> Any | None:
        payload = self._client.get(key)
        if payload is None:
            return None
        return json.loads(payload)

    def set(self, key: str, value: Any, ttl_seconds: int) -> None:
        self._client.set(key, json.dumps(value, ensure_ascii=False), ex=ttl_seconds)

    def delete_prefix(self, prefix: str) -> None:
        cursor = 0
        while True:
            cursor, keys = self._client.scan(cursor=cursor, match=f"{prefix}*", count=100)
            if keys:
                self._client.delete(*keys)
            if cursor == 0:
                break


@lru_cache
def get_cache() -> CacheBackend:
    settings = get_settings()
    if settings.cache_backend == "redis" and settings.redis_url:
        try:
            return RedisCache(settings.redis_url, settings.cache_ttl_seconds)
        except Exception:
            logger.exception("Redis unavailable; falling back to memory cache")
    return MemoryCache(settings.cache_ttl_seconds)
