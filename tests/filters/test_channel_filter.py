import datetime
import pytest

from slack_archiver.filters.channel_filter import ChannelFilter
from slack_archiver.models import ProcessedMessage


def test_in_channel() -> None:
    filter = ChannelFilter(channels=["general", "pets"])
    message = ProcessedMessage(
        text="message we archive because it's in #general",
        user_name="anyone",
        channel_name="general",
        timestamp=datetime.datetime.now().isoformat()
    )
    result = filter.should_process(message)
    assert result is True

def test_not_in_channel() -> None:
    filter = ChannelFilter(channels=["general", "pets"])
    message = ProcessedMessage(
        text="message we ignore",
        user_name="anyone",
        channel_name="sales",
        timestamp=datetime.datetime.now().isoformat()
    )
    result = filter.should_process(message)
    assert result is False
