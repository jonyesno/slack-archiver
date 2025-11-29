"""tests for text output handler."""

import datetime

import pytest

from slack_archiver.models import ProcessedMessage
from slack_archiver.outputs.text_output import TextOutput


def test_text_output_send(capsys: pytest.CaptureFixture) -> None:
    message = ProcessedMessage(
        text="important message we should archive",
        user_name="the boss",
        channel_name="general",
        timestamp=datetime.datetime.now().isoformat()
    )
    TextOutput().send(message)
    assert "the boss" in capsys.readouterr().out

def test_text_output_format(capsys: pytest.CaptureFixture) -> None:
    """test that text output formats messages correctly."""

    timestamp = datetime.datetime.now().isoformat()
    message = ProcessedMessage(
        text="important message we should archive",
        user_name="the boss",
        channel_name="general",
        timestamp=timestamp
    )
    TextOutput().send(message)
    lines = capsys.readouterr().out.strip().split('\n')
    assert len(lines) == 3
    assert lines[0].startswith("[general]")
    assert timestamp in lines[1]
    assert "important message" in lines[2]
