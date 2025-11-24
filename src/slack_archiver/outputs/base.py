"""abstract base class for output handlers."""

from abc import ABC, abstractmethod
from slack_archiver.models import ProcessedMessage
from typing import Any


class OutputHandler(ABC):
    """abstract base class for all output handlers.

    output handlers receive processed messages and send them to
    various destinations (text files, email, etc.).
    """

    @abstractmethod
    def send(self, message: ProcessedMessage) -> None:
        """send a processed message to the output destination.

        args:
            message: processed message dictionary containing:
                - user_name: resolved user name
                - channel_name: resolved channel name
                - timestamp: formatted timestamp
                - text: original message text
        """
        ...
