from typing import Any

from slack_bolt import App

from slack_archiver.filters.base import MessageFilter
from slack_archiver.models import ProcessedMessage
from slack_archiver.outputs.base import OutputHandler
from slack_archiver.resolvers.slack_resolver import SlackResolver

import logging
import json
import pprint


logger = logging.getLogger(__name__)

class EventReceiver:
    """receives and processes slack message events.

    listens for message events from slack, resolves user and channel ids,
    applies filters, and sends matching messages to configured output handlers.
    """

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
            message_filter: filter to apply to messages
            resolver: resolver for user and channel ids
            outputs: list of output handlers to send matching messages to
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
        """handle incoming slack message events.

        resolves user and channel ids, creates processed message, applies filters,
        and sends to output handlers if the message passes the filter.

        args:
            event: slack message event dictionary
            say: slack bolt say function (unused)
        """
        logger.debug(json.dumps(event, indent=4, sort_keys=True, ensure_ascii=False))

        if event.get("type", "") != "message":
            logger.debug("ignoring non-message event")
            return

        if event.get("subtype", "") == "message_deleted":
            logger.debug("ignoring message deleted event")
            return


        user_name = self.resolver.resolve_user(event['user'])
        channel_name = self.resolver.resolve_channel(event['channel'])
        timestamp = self.resolver.format_timestamp(event['ts'])

        processed = ProcessedMessage(
            timestamp=timestamp,
            channel_name=channel_name,
            user_name=user_name,
            text=event['text']
        )

        logger.debug(f"received message from {user_name}")

        if not self.message_filter.should_process(processed):
            logger.debug("message failed filter")
            return

        logger.debug("message passed filter")


        for output in self.outputs:
              output.send(processed)

