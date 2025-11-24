"""gmail smtp output handler."""

from typing import Any

from slack_archiver.outputs.base import OutputHandler
from slack_archiver.models import ProcessedMessage

class GmailOutput(OutputHandler):
    """outputs processed messages via gmail smtp with oauth authentication."""

    def __init__(self, recipient_email: str) -> None:
        """initialize the gmail output handler.

        args:
            recipient_email: email address to send messages to
        """
        self.recipient_email = recipient_email
        # todo: initialize gmail oauth credentials and smtp client

    def send(self, message: ProcessedMessage) -> None:
        """send the message via gmail smtp.

        args:
            message: processed message dictionary
        """
        # todo: implement gmail output
        # this is a phase 2 feature - you can leave this for later
        raise NotImplementedError("gmail output not yet implemented")
