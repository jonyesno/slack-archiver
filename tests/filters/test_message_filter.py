"""tests for message filtering."""

import pytest

from slack_archiver.filters.message_filter import MessageFilter


def test_contains_string_match() -> None:
    """test that filter matches messages containing target string."""
    filter = MessageFilter(contains="!archive")
    message = { "text": "!archive this message" }
    result = filter.should_process(message)
    assert result is True

def test_contains_string_no_match() -> None:
    """test that filter rejects messages without target string."""
    filter = MessageFilter(contains="!archive")
    message = { "text": "some boring message" }
    result = filter.should_process(message)
    assert result is False

def test_contains_case_insensitive() -> None:
    """test that filter is case insensitive."""
    filter = MessageFilter(contains="!archive")
    message = { "text": "!ARCHIVE this message" }
    result = filter.should_process(message)
    assert result is True

def test_missing_text_key() -> None:
    """test that filter handles messages without text key gracefully."""
    filter = MessageFilter(contains="!archive")
    message = { "other-field": 123 }
    result = filter.should_process(message)
    assert result is False

def test_filter_is_not_empty_string() -> None:
    with pytest.raises(ValueError, match="contains parameter must not be empty string"):
        filter = MessageFilter(contains="")
