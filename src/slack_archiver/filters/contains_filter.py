from slack_archiver.filters.base import MessageFilter
from slack_archiver.models import ProcessedMessage


class ContainsFilter(MessageFilter):
    """filter messages by text content, optionally restricted to specific channels."""

    def __init__(self, contains: str, channels: list[str] | None = None) -> None:
        """initialize the contains filter.

        args:
            contains: text string to search for (case-insensitive)
            channels: optional list of channel names to restrict search to
        """
        self.channels = channels
        self.contains = contains

    def should_process(self, message: ProcessedMessage) -> bool:
        """check if the message contains the specified text.

        performs case-insensitive search. if channels are specified,
        only matches messages from those channels.

        args:
            message: processed message to check

        returns:
            true if the message contains the text and is from an allowed channel
        """
        if self.channels is not None and message.channel_name not in self.channels:
            return False

        return self.contains.lower() in message.text.lower()
