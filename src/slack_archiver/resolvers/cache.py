"""simple caching mechanism for slack api responses."""

from typing import Any

from cachetools import TTLCache


class Cache:
    """simple in-memory cache with ttl support."""

    def __init__(self, ttl_seconds: int = 3600, max_size: int = 1000) -> None:
        """initialize the cache.

        args:
            ttl_seconds: time to live for cached items in seconds
            max_size: maximum number of items to cache
        """
        self.ttl_seconds = ttl_seconds
        self.max_size = max_size
        self.cache: TTLCache[str, Any] = TTLCache(maxsize=max_size, ttl=ttl_seconds)


    def get(self, key: str) -> Any | None:
        """retrieve a value from the cache.

        args:
            key: cache key

        returns:
            cached value if present and not expired, none otherwise
        """
        return self.cache.get(key)

    def set(self, key: str, value: Any) -> None:
        """store a value in the cache.

        args:
            key: cache key
            value: value to cache
        """
        self.cache[key] = value

    def clear(self) -> None:
        """clear all entries from the cache."""
        self.cache.clear()
