"""plain text output handler."""

from typing import Any

from slack_archiver.outputs.base import OutputHandler


class TextOutput(OutputHandler):
    """outputs processed messages as plain text to stdout."""

    def send(self, message: dict[str, Any]) -> None:
        """print the message to stdout in a readable format.

        args:
            message: processed message dictionary
        """
        # todo: implement text output
        # hint: format the message nicely and print it
        # example: "[2024-01-15 10:30] #general - john doe: urgent issue"
        raise NotImplementedError("you need to implement this method")
