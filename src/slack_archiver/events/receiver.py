"""slack events api receiver and processor."""

from typing import Any

from slack_bolt import App

from slack_archiver.filters.message_filter import MessageFilter
from slack_archiver.outputs.base import OutputHandler
from slack_archiver.resolvers.slack_resolver import SlackResolver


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
        # todo: register a handler for "message" events
        # hint: use @self.app.event("message") decorator or app.event() method
        # the handler should call self._handle_message()
        pass

    def _handle_message(self, event: dict[str, Any], say: Any) -> None:
        """handle incoming message events.

        args:
            event: slack message event dictionary
            say: function to send messages back to slack
        """
        # todo: implement message handling logic
        # 1. check if message should be processed using self.message_filter
        # 2. if yes, resolve user, channel, and timestamp using self.resolver
        # 3. create a processed message dictionary
        # 4. send to all output handlers
        raise NotImplementedError("you need to implement this method")

    def start(self, port: int = 3000) -> None:
        """start the slack app server.

        args:
            port: port number to listen on
        """
        # todo: start the slack app
        # hint: self.app.start(port=port)
        raise NotImplementedError("you need to implement this method")
