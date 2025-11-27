import datetime

import pytest

from slack_archiver.config import FilterConfig
from slack_archiver.filters.base import MessageFilter
from slack_archiver.filters.channel_filter import ChannelFilter
from slack_archiver.filters.composite_filter import CompositeFilter
from slack_archiver.filters.contains_filter import ContainsFilter
from slack_archiver.filters.factory import create_composite_filter, create_filter
from slack_archiver.models import ProcessedMessage


def test_create_filter_channel() -> None:
    config = FilterConfig(type="channel", channels=["general", "pets"])
    filter = create_filter(config=config)

    assert isinstance(filter, ChannelFilter)

    message = ProcessedMessage(
        text="some message",
        channel_name="general",
        user_name="bob",
        timestamp=datetime.datetime.now().isoformat()
    )
    assert filter.should_process(message) is True


def test_create_filter_contains() -> None:
    config = FilterConfig(type="contains", text="!archive")
    filter = create_filter(config=config)

    assert isinstance(filter, ContainsFilter)

    message = ProcessedMessage(
        text="very imporant message to !archive",
        channel_name="general",
        user_name="bob",
        timestamp=datetime.datetime.now().isoformat()
    )
    assert filter.should_process(message) is True


def test_create_filter_contains_with_channels() -> None:
    config = FilterConfig(type="contains", text="!archive", channels=["sales"])
    filter = create_filter(config=config)

    assert isinstance(filter, ContainsFilter)

    # verify it works
    message = ProcessedMessage(
        text="something important !archive",
        channel_name="sales",
        user_name="bob",
        timestamp=datetime.datetime.now().isoformat()
    )
    assert filter.should_process(message) is True


def test_create_filter_invalid_type() -> None:
    config = FilterConfig(type="channel", channels=["general"])
    config.type = "invalid"  # type: ignore

    with pytest.raises(ValueError, match="unknown filter type: invalid"):
        create_filter(config=config)

def test_create_composite_filter() -> None:
    configs = [
        FilterConfig(type="channel", channels=["general"]),
        FilterConfig(type="contains", text="!archive")
    ]

    filter = create_composite_filter(configs=configs)

    assert isinstance(filter, CompositeFilter)

    message = ProcessedMessage(
        text="totally normal message",
        channel_name="general",  # matches first filter
        user_name="bob",
        timestamp=datetime.datetime.now().isoformat()
    )
    assert filter.should_process(message) is True


def test_create_composite_filter_empty() -> None:
    configs = []

    filter = create_composite_filter(configs=configs)

    assert isinstance(filter, CompositeFilter)

    message = ProcessedMessage(
        text="some boring message",
        channel_name="sales",
        user_name="bob",
        timestamp=datetime.datetime.now().isoformat()
    )
    assert filter.should_process(message) is False
