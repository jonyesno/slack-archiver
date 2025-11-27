from slack_archiver.filters.base import MessageFilter
from slack_archiver.models import ProcessedMessage


class CompositeFilter(MessageFilter):
    """combines multiple filters with OR logic - matches if any child filter matches."""

    def __init__(self, filters: list[MessageFilter]):
        self.filters = filters

    def should_process(self, message: ProcessedMessage) -> bool:
        return any(f.should_process(message) for f in self.filters)
