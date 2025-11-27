"""plain text output handler."""


from slack_archiver.models import ProcessedMessage
from slack_archiver.outputs.base import OutputHandler


class TextOutput(OutputHandler):

    def send(self, message: ProcessedMessage) -> None:

        print(f"[{message.channel_name}] #{message.user_name}" + "\n" + f"{message.timestamp}" + "\n" + f"{message.text}")
