from slack_archiver.filters.base import MessageFilter
from slack_archiver.models import ProcessedMessage


class CompositeFilter(MessageFilter):
    """combines multiple filters with OR logic - matches if any child filter matches."""

    def __init__(self, filters: list[MessageFilter]):
        """initialize the composite filter.

        args:
            filters: list of filters to combine with OR logic
        """
        self.filters = filters

    def should_process(self, message: ProcessedMessage) -> bool:
        """check if the message matches any of the child filters.

        args:
            message: processed message to check

        returns:
            true if any child filter returns true
        """
        return any(f.should_process(message) for f in self.filters)
