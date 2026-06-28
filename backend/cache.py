"""
Simple in-memory catalog cache with TTL-based invalidation.
"""
from __future__ import annotations
import time
import threading
from typing import TypeVar, Generic, Callable

from config import CACHE_TTL_SECONDS

T = TypeVar("T")


class TTLCache(Generic[T]):
    """Thread-safe in-memory cache with a time-to-live."""

    def __init__(self, ttl: int = CACHE_TTL_SECONDS) -> None:
        self._ttl = ttl
        self._value: T | None = None
        self._expires_at: float = 0.0
        self._lock = threading.Lock()

    def get(self, loader: Callable[[], T]) -> T:
        """Return cached value, or call loader() to refresh if stale/missing."""
        with self._lock:
            if self._value is None or time.monotonic() > self._expires_at:
                self._value = loader()
                self._expires_at = time.monotonic() + self._ttl
            return self._value

    def invalidate(self) -> None:
        """Force the next get() call to refresh from the loader."""
        with self._lock:
            self._value = None
            self._expires_at = 0.0
