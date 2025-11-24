"""tests for slack resolver."""

from unittest.mock import Mock

import datetime
import pytest

from slack_archiver.resolvers.slack_resolver import SlackResolver
from slack_archiver.resolvers.cache import Cache


class TestSlackResolver:
    """tests for the slackresolver class."""

    def test_resolve_user_without_cache(self) -> None:
        """test user resolution when not in cache."""

        mock_client = Mock()
        mock_client.users_info.return_value = {
            "ok": True,
            "user": {
                "id": "U123456",
                "real_name": "Big Boss",
                "name": "boss"
            }
        }

        cache    = Cache(ttl_seconds=3600, max_size=100)
        resolver = SlackResolver(client=mock_client, cache=cache)

        result = resolver.resolve_user(user_id="U123456")

        assert result == "boss"

        mock_client.users_info.assert_called_once_with(user="U123456")

    def test_resolve_user_with_cache(self) -> None:

        mock_client = Mock()
        mock_client.users_info.return_value = {
            "ok": True,
            "user": {
                "id": "U123456",
                "real_name": "Big Boss",
                "name": "boss"
            }
        }

        cache    = Cache(ttl_seconds=3600, max_size=100)
        resolver = SlackResolver(client=mock_client, cache=cache)

        result = resolver.resolve_user(user_id="U123456")
        result = resolver.resolve_user(user_id="U123456")

        mock_client.users_info.assert_called_once_with(user="U123456")

    def test_resolve_channel(self) -> None:
        mock_client = Mock()
        mock_client.conversations_info.return_value = {
            "ok": True,
            "channel": {
                "id": "C1234567",
                "name": "general"
            }
        }

        cache    = Cache(ttl_seconds=3600, max_size=100)
        resolver = SlackResolver(client=mock_client, cache=cache)

        result = resolver.resolve_channel(channel_id="C123456")

        assert result == "general"

        mock_client.conversations_info.assert_called_once_with(channel="C123456")

    def test_format_timestamp(self) -> None:
        cache    = Cache(ttl_seconds=3600, max_size=100)
        resolver = SlackResolver(Mock, Mock)

        result = resolver.format_timestamp("1234567890.123456")

        assert result.startswith("2009-02-13T")
        assert result == "2009-02-13T23:31:30.123456"
