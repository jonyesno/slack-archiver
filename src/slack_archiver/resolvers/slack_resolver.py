"""resolve slack ids to human-readable names."""

from datetime import datetime
from typing import Optional

from slack_sdk import WebClient

from slack_archiver.resolvers.cache import Cache


class SlackResolver:
    """resolves slack user, channel, and timestamp ids using the slack web api."""

    def __init__(self, client: WebClient, cache: Cache) -> None:
        """initialize the resolver.

        args:
            client: slack web api client
            cache: cache instance for storing resolved values
        """
        self.client = client
        self.cache = cache

    def resolve_user(self, user_id: str) -> str:
        """resolve a user id to a human-readable name.

        args:
            user_id: slack user id (e.g., "U123456")

        returns:
            user's real name or display name
        """
        # todo: implement user resolution
        # hint: check cache first, then call client.users_info() if needed
        # store result in cache before returning
        raise NotImplementedError("you need to implement this method")

    def resolve_channel(self, channel_id: str) -> str:
        """resolve a channel id to a human-readable name.

        args:
            channel_id: slack channel id (e.g., "C123456")

        returns:
            channel name (without the # prefix)
        """
        # todo: implement channel resolution
        # hint: check cache first, then call client.conversations_info() if needed
        raise NotImplementedError("you need to implement this method")

    def format_timestamp(self, ts: str) -> str:
        """format a slack timestamp to a human-readable datetime string.

        args:
            ts: slack timestamp (e.g., "1234567890.123456")

        returns:
            formatted datetime string
        """
        # todo: implement timestamp formatting
        # hint: slack timestamps are unix timestamps with microseconds
        # convert to datetime and format as needed
        raise NotImplementedError("you need to implement this method")
