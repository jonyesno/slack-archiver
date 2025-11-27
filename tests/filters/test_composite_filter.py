import datetime

from slack_archiver.filters.channel_filter import ChannelFilter
from slack_archiver.filters.composite_filter import CompositeFilter
from slack_archiver.filters.contains_filter import ContainsFilter
from slack_archiver.models import ProcessedMessage


def test_composite_or_logic_first_matches() -> None:
    """test that composite returns true if first filter matches."""
    channel_filter = ChannelFilter(channels=["general"])
    contains_filter = ContainsFilter(contains="urgent")
    composite = CompositeFilter(filters=[channel_filter, contains_filter])

    message = ProcessedMessage(
        text="normal message",
        channel_name="general",  # matches channel filter
        user_name="bob",
        timestamp=datetime.datetime.now().isoformat()
    )
    assert composite.should_process(message) is True


def test_composite_or_logic_second_matches() -> None:
    """test that composite returns true if second filter matches."""
    channel_filter = ChannelFilter(channels=["general"])
    contains_filter = ContainsFilter(contains="urgent")
    composite = CompositeFilter(filters=[channel_filter, contains_filter])

    message = ProcessedMessage(
        text="urgent issue",  # matches contains filter
        channel_name="random",
        user_name="bob",
        timestamp=datetime.datetime.now().isoformat()
    )
    assert composite.should_process(message) is True


def test_composite_or_logic_both_match() -> None:
    channel_filter = ChannelFilter(channels=["general"])
    contains_filter = ContainsFilter(contains="!archive")
    composite = CompositeFilter(filters=[channel_filter, contains_filter])

    message = ProcessedMessage(
        text="important thing",  # matches contains filter
        channel_name="general",  # matches channel filter
        user_name="bob",
        timestamp=datetime.datetime.now().isoformat()
    )
    assert composite.should_process(message) is True


def test_composite_or_logic_none_match() -> None:
    channel_filter = ChannelFilter(channels=["general"])
    contains_filter = ContainsFilter(contains="!archive")
    composite = CompositeFilter(filters=[channel_filter, contains_filter])

    message = ProcessedMessage(
        text="unexciting message", # doesn't match contains filter
        channel_name="pets",       # doesn't match channel filter
        user_name="bob",
        timestamp=datetime.datetime.now().isoformat()
    )
    assert composite.should_process(message) is False


def test_composite_empty_filters() -> None:
    composite = CompositeFilter(filters=[])

    message = ProcessedMessage(
        text="general bants",
        channel_name="sales",
        user_name="bob",
        timestamp=datetime.datetime.now().isoformat()
    )
    assert composite.should_process(message) is False
