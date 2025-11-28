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

    def __init__(
        self,
        app: App,
        message_filter: MessageFilter,
        resolver: SlackResolver,
        outputs: list[OutputHandler],
    ) -> None:
        self.app = app
        self.message_filter = message_filter
        self.resolver = resolver
        self.outputs = outputs

        # register event handlers
        self._register_handlers()

    def _register_handlers(self) -> None:
        self.app.event("message")(self._handle_message)

    def _handle_message(self, event: dict[str, Any], say: Any) -> None:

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

