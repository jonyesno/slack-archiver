"""plain text output handler."""

from typing import Any

from slack_archiver.models import ProcessedMessage
from slack_archiver.outputs.base import OutputHandler

class TextOutput(OutputHandler):
    """outputs processed messages as plain text to stdout."""

    def send(self, message: ProcessedMessage) -> None:
        """print the message to stdout in a readable format.

        args:
            message: processed message dictionary
        """

        print(f"[{message['channel_name']}] #{message['user_name']}" + "\n" + f"#{message['timestamp']}" + "\n" + f"{message['text']}")
