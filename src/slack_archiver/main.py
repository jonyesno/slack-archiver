"""main entry point for the slack archiver."""

import os

from dotenv import load_dotenv
from slack_bolt import App
from slack_sdk import WebClient

from slack_archiver.events.receiver import EventReceiver
from slack_archiver.filters.message_filter import MessageFilter
from slack_archiver.outputs.text_output import TextOutput
from slack_archiver.resolvers.cache import Cache
from slack_archiver.resolvers.slack_resolver import SlackResolver


def main() -> None:
    """initialize and start the slack archiver."""
    # load environment variables from .env file
    load_dotenv()

    # todo: get configuration from environment variables
    # hint: use os.getenv() to read SLACK_BOT_TOKEN, SLACK_APP_TOKEN, etc.
    # see .env.example for available variables

    # todo: create slack bolt app
    # hint: app = App(token=..., signing_secret=...)

    # todo: create web client for api calls
    # hint: client = WebClient(token=...)

    # todo: create cache instance
    # hint: cache = Cache(ttl_seconds=..., max_size=...)

    # todo: create resolver
    # hint: resolver = SlackResolver(client=client, cache=cache)

    # todo: create message filter
    # hint: filter = MessageFilter(contains=...)

    # todo: create output handlers
    # hint: outputs = [TextOutput()]

    # todo: create event receiver
    # hint: receiver = EventReceiver(app=app, message_filter=filter, ...)

    # todo: start the app
    # hint: receiver.start(port=...)

    print("slack archiver is starting...")
    raise NotImplementedError("you need to implement the main function")


if __name__ == "__main__":
    main()
