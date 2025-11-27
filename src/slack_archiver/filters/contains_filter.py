from slack_archiver.filters.base import MessageFilter
from slack_archiver.models import ProcessedMessage


class ContainsFilter(MessageFilter):
    """filter messages by text content, optionally restricted to specific channels."""

    def __init__(self, contains: str, channels: list[str] | None = None) -> None:
        self.channels = channels
        self.contains = contains

    def should_process(self, message: ProcessedMessage) -> bool:

        if self.channels is not None and message.channel_name not in self.channels:
            return False

        return self.contains.lower() in message.text.lower()
