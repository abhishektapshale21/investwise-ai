"""
cache_service.py

Thread-safe in-memory caching system with TTL and resilient stale-data fallback
for Market Intelligence. Allows fast retrieval of live news, sentiment, indicators,
and context without repeated API calls.
"""

import time
import threading
from typing import Any, Callable, Optional, Dict, Tuple


class CacheEntry:
    def __init__(self, value: Any, ttl_seconds: int):
        self.value = value
        self.created_at = time.time()
        self.expires_at = self.created_at + ttl_seconds

    def is_expired(self) -> bool:
        return time.time() > self.expires_at


class MarketIntelligenceCache:
    def __init__(self):
        self._cache: Dict[str, CacheEntry] = {}
        self._stale_cache: Dict[str, Any] = {}
        self._lock = threading.RLock()

    def get(self, key: str) -> Optional[Any]:
        with self._lock:
            entry = self._cache.get(key)
            if entry is None:
                return None
            if entry.is_expired():
                # Store in stale cache before removal for fallback resilience
                self._stale_cache[key] = entry.value
                del self._cache[key]
                return None
            return entry.value

    def set(self, key: str, value: Any, ttl_seconds: int = 600) -> None:
        with self._lock:
            entry = CacheEntry(value, ttl_seconds)
            self._cache[key] = entry
            self._stale_cache[key] = value

    def get_stale_fallback(self, key: str) -> Optional[Any]:
        """Returns cached data even if expired, for graceful offline degradation."""
        with self._lock:
            if key in self._cache:
                return self._cache[key].value
            return self._stale_cache.get(key)

    def delete(self, key: str) -> None:
        with self._lock:
            self._cache.pop(key, None)
            self._stale_cache.pop(key, None)

    def clear(self) -> None:
        with self._lock:
            self._cache.clear()
            self._stale_cache.clear()

    def get_or_compute(self, key: str, compute_fn: Callable[[], Any], ttl_seconds: int = 600) -> Any:
        cached = self.get(key)
        if cached is not None:
            return cached
        try:
            val = compute_fn()
            if val is not None:
                self.set(key, val, ttl_seconds)
            return val
        except Exception:
            # Try stale fallback
            fallback = self.get_stale_fallback(key)
            if fallback is not None:
                return fallback
            raise


# Global singleton cache instance
market_cache = MarketIntelligenceCache()
