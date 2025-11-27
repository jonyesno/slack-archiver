import pytest

from slack_archiver.resolvers.cache import Cache


class TestCache:

    def test_cache_get_set(self) -> None:
        """test basic cache get and set operations."""

        cache = Cache()
        cache.set(key = "foo", value = "bar")

        assert cache.get(key = "foo") == "bar"

        pass

    def test_cache_miss(self) -> None:
        # todo: implement this test
        pass

    def test_cache_clear(self) -> None:
        # todo: implement this test
        pass
