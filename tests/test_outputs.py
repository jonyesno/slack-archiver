"""tests for output handlers."""

import pytest

from slack_archiver.outputs.text_output import TextOutput


def test_text_output_send(capsys: pytest.CaptureFixture) -> None:
    """test that text output prints formatted messages."""
    # todo: implement this test
    # hint: create a TextOutput and call send() with a message dict
    # use capsys.readouterr() to capture the printed output
    # assert that the output contains the expected information
    pass


def test_text_output_format() -> None:
    """test that text output formats messages correctly."""
    # todo: implement this test
    # hint: verify the exact format of the output string
    pass
