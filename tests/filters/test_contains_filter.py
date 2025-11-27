import datetime
import pytest

from slack_archiver.filters.contains_filter import ContainsFilter
from slack_archiver.models import ProcessedMessage


def test_contains_string_match() -> None:
    filter = ContainsFilter(contains="!archive")
    message = ProcessedMessage(
        text="important message we should !archive",
        user_name="the boss",
        channel_name="general",
        timestamp=datetime.datetime.now().isoformat()
    )
    result = filter.should_process(message)
    assert result is True

def test_contains_string_no_match() -> None:
    filter = ContainsFilter(contains="!archive")
    message = ProcessedMessage(
        text="boring message we should not archive",
        user_name="the boss",
        channel_name="general",
        timestamp=datetime.datetime.now().isoformat()
    )
    result = filter.should_process(message)
    assert result is False

def test_contains_case_insensitive() -> None:
    filter = ContainsFilter(contains="!archive")
    message = ProcessedMessage(
        text="important message we should !ARCHIVE",
        user_name="the boss",
        channel_name="general",
        timestamp=datetime.datetime.now().isoformat()
    )
    result = filter.should_process(message)
    assert result is True

def test_contains_string_in_specific_channel() -> None:
    filter = ContainsFilter(contains="urgent", channels=["support"])
    message = ProcessedMessage(
        text="urgent issue",
        user_name="bob",
        channel_name="support",  # in allowed channels
        timestamp=datetime.datetime.now().isoformat()
    )
    assert filter.should_process(message) is True

def test_contains_string_not_in_specific_channel() -> None:
    filter = ContainsFilter(contains="urgent", channels=["support"])
    message = ProcessedMessage(
        text="urgent issue",
        user_name="bob",
        channel_name="general",  # NOT in allowed channels
        timestamp=datetime.datetime.now().isoformat()
    )
    assert filter.should_process(message) is False
