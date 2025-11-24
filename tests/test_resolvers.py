"""tests for slack id resolution and caching."""

from unittest.mock import Mock

import pytest

from slack_archiver.resolvers.cache import Cache
from slack_archiver.resolvers.slack_resolver import SlackResolver


class TestCache:
    """tests for the cache class."""

    def test_cache_get_set(self) -> None:
        """test basic cache get and set operations."""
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


class TestSlackResolver:
    """tests for the slackresolver class."""

    def test_resolve_user_without_cache(self) -> None:
        """test user resolution when not in cache."""
        # todo: implement this test
        # hint: use Mock() to create a fake slack client
        # set up the mock to return a specific response
        # verify that the resolver calls the api and returns the right name
        pass

    def test_resolve_user_with_cache(self) -> None:
        """test that user resolution uses cache on second call."""
        # todo: implement this test
        # hint: call resolve_user twice with same id
        # verify that the slack api is only called once
        pass

    def test_resolve_channel(self) -> None:
        """test channel resolution."""
        # todo: implement this test
        pass

    def test_format_timestamp(self) -> None:
        """test timestamp formatting."""
        # todo: implement this test
        # hint: slack timestamps are like "1234567890.123456"
        pass
