from slack_archiver.filters.base import MessageFilter
from slack_archiver.models import ProcessedMessage


class ChannelFilter(MessageFilter):
    """filter messages by channel name."""

    def __init__(self, channels: list[str]) -> None:
        """initialize the channel filter.

        args:
            channels: list of channel names to match (without # prefix)
        """
        self.channels = set(channels)

    def should_process(self, message: ProcessedMessage) -> bool:
        """check if the message is from one of the specified channels.

        args:
            message: processed message to check

        returns:
            true if the message's channel is in the configured list
        """
        return message.channel_name in self.channels
