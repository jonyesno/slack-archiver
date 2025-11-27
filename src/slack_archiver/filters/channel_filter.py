from slack_archiver.filters.base import MessageFilter
from slack_archiver.models import ProcessedMessage


class ChannelFilter(MessageFilter):
    """filter messages by channel name."""

    def __init__(self, channels: list[str]) -> None:
        self.channels = set(channels)

    def should_process(self, message: ProcessedMessage) -> bool:

        return message.channel_name in self.channels
