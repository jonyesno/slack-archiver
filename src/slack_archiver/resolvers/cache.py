"""simple caching mechanism for slack api responses."""

from typing import Any, Optional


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
        # todo: initialize cache storage
        # hint: look at cachetools.TTLCache

    def get(self, key: str) -> Optional[Any]:
        """retrieve a value from the cache.

        args:
            key: cache key

        returns:
            cached value if present and not expired, none otherwise
        """
        # todo: implement cache retrieval
        raise NotImplementedError("you need to implement this method")

    def set(self, key: str, value: Any) -> None:
        """store a value in the cache.

        args:
            key: cache key
            value: value to cache
        """
        # todo: implement cache storage
        raise NotImplementedError("you need to implement this method")

    def clear(self) -> None:
        """clear all items from the cache."""
        # todo: implement cache clearing
        raise NotImplementedError("you need to implement this method")
