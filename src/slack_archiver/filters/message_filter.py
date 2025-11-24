"""message filtering logic."""

from typing import Any


class MessageFilter:
    """filters slack messages based on configurable conditions."""

    def __init__(self, contains: str) -> None:
        """initialize the filter with a string to search for.

        args:
            contains: string that must be present in the message text
        """
        if contains == "":
            raise ValueError("contains parameter must not be empty string")

        self.contains = contains

    def should_process(self, message: dict[str, Any]) -> bool:
        """determine if a message should be processed.

        args:
            message: slack message event dictionary

        returns:
            true if the message should be processed, false otherwise
        """

        return self.contains.lower() in message.get('text', '').lower()
