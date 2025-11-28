"""abstract base class for message filters."""

from abc import ABC, abstractmethod

from slack_archiver.models import ProcessedMessage


class MessageFilter(ABC):
    """abstract base class for all message filters.

    message filters determine wheth to deliver a message to the output handlers
    different filters apply different criteria (specific text match, channel name, etc.)
    """

    @abstractmethod
    def should_process(self, message: ProcessedMessage) -> bool:
        """determine if a message should be processed.

        args:
            message: processed message containing resolved user/channel names

        returns:
            true if the message matches the filter criteria
        """
        ...
