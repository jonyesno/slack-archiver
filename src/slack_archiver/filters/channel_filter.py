from slack_archiver.filters.base import MessageFilter
from slack_archiver.models import ProcessedMessage


class ChannelFilter(MessageFilter):

    def __init__(self, channels: list[str]) -> None:
        if not channels:
            raise ValueError("contains parameter must not be empty string")

        self.channels = channels

    def should_process(self, message: ProcessedMessage) -> bool:

        return message.channel_name in self.channels
