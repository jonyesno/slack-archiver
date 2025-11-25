"""main entry point for the slack archiver."""

import os

from dotenv import load_dotenv
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from slack_sdk import WebClient

from slack_archiver.events.receiver import EventReceiver
from slack_archiver.filters.message_filter import MessageFilter
from slack_archiver.outputs.gmail_output import GmailOutput
from slack_archiver.outputs.text_output import TextOutput
from slack_archiver.resolvers.cache import Cache
from slack_archiver.resolvers.slack_resolver import SlackResolver


def main() -> None:
    """initialize and start the slack archiver."""
    # load environment variables from .env file
    load_dotenv()

    # get configuration from environment
    bot_token = os.getenv("SLACK_BOT_TOKEN")
    app_token = os.getenv("SLACK_APP_TOKEN")
    filter_contains = os.getenv("FILTER_CONTAINS", "!archive")
    cache_ttl = int(os.getenv("CACHE_TTL_SECONDS", "3600"))
    cache_max = int(os.getenv("CACHE_MAX_SIZE", "1000"))

    gmail_recipient=os.getenv("GMAIL_RECIPIENT")
    gmail_credentials_file=os.getenv("GMAIL_CREDENTIALS_FILE")

    # validate required tokens
    if not bot_token:
        raise ValueError("SLACK_BOT_TOKEN environment variable is required")
    if not app_token:
        raise ValueError("SLACK_APP_TOKEN environment variable is required")

    # create slack app and client
    app = App(token=bot_token)
    client = WebClient(token=bot_token)  # Use BOT token, not APP token!
    cache = Cache(ttl_seconds=cache_ttl, max_size=cache_max)

    # create components
    resolver = SlackResolver(client=client, cache=cache)
    filter = MessageFilter(contains=filter_contains)
    outputs = [TextOutput()]
    if gmail_recipient:
        outputs.append(GmailOutput(recipient_email=gmail_recipient,credentials_file=gmail_credentials_file))

    # create event receiver
    receiver = EventReceiver(app=app, message_filter=filter, resolver=resolver, outputs=outputs)

    # start socket mode handler
    handler = SocketModeHandler(app, app_token)

    print("slack archiver is starting...")
    handler.start()


if __name__ == "__main__":
    main()
