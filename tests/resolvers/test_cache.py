"""tests for cache."""

import pytest

from slack_archiver.resolvers.cache import Cache


class TestCache:
    """tests for the cache class."""

    def test_cache_get_set(self) -> None:
        """test basic cache get and set operations."""

        cache = Cache()
        cache.set(key = "foo", value = "bar")

        assert cache.get(key = "foo") == "bar"

        # todo: implement this test
        # hint: create a Cache, set a value, then get it back
        pass

    def test_cache_miss(self) -> None:
        """test that cache returns none for missing keys."""
        # todo: implement this test
        pass

    def test_cache_clear(self) -> None:
        """test that clear removes all items from cache."""
        # todo: implement this test
        pass
