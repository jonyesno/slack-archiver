"""plain text output handler."""


from slack_archiver.models import ProcessedMessage
from slack_archiver.outputs.base import OutputHandler


class TextOutput(OutputHandler):
    """outputs processed messages to console/stdout."""

    def send(self, message: ProcessedMessage) -> None:
        """print the message to stdout.

        args:
            message: processed message to print
        """
        print(f"[{message.channel_name}] #{message.user_name}" + "\n" + f"{message.timestamp}" + "\n" + f"{message.text}")
