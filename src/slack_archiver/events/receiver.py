"""slack events api receiver and processor."""

from typing import Any

from slack_bolt import App

from slack_archiver.filters.message_filter import MessageFilter
from slack_archiver.outputs.base import OutputHandler
from slack_archiver.resolvers.slack_resolver import SlackResolver
from slack_archiver.models import ProcessedMessage

import logging
logger = logging.getLogger(__name__)

class EventReceiver:
    """receives and processes slack events."""

    def __init__(
        self,
        app: App,
        message_filter: MessageFilter,
        resolver: SlackResolver,
        outputs: list[OutputHandler],
    ) -> None:
        """initialize the event receiver.

        args:
            app: slack bolt app instance
            message_filter: filter for determining which messages to process
            resolver: resolver for converting ids to human-readable names
            outputs: list of output handlers to send processed messages to
        """
        self.app = app
        self.message_filter = message_filter
        self.resolver = resolver
        self.outputs = outputs

        # register event handlers
        self._register_handlers()

    def _register_handlers(self) -> None:
        """register event handlers with the slack app."""
        self.app.event("message")(self._handle_message)

    def _handle_message(self, event: dict[str, Any], say: Any) -> None:
        """handle incoming message events.

        args:
            event: slack message event dictionary
            say: function to send messages back to slack
        """

        if event["type"] != "message":
            return

        user_name = self.resolver.resolve_user(event['user'])
        channel_name = self.resolver.resolve_channel(event['channel'])
        timestamp = self.resolver.format_timestamp(event['ts'])

        logger.debug(f"received message from {user_name}")
        if not self.message_filter.should_process(event):
            logger.debug("message failed filter")
            return

        logger.debug("message passed filter")

        processed = ProcessedMessage(
            timestamp=timestamp,
            channel_name=channel_name,
            user_name=user_name,
            text=event['text']
        )

        for output in self.outputs:
              output.send(processed)

