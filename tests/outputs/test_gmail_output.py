"""tests for gmail output handler."""

from email.mime.multipart import MIMEMultipart
from unittest.mock import MagicMock, Mock, patch

import pytest

from slack_archiver.models import ProcessedMessage
from slack_archiver.outputs.gmail_output import GmailOutput
from slack_archiver.outputs.email_builder import build_email


class TestGmailOutput:
    """tests for gmail output."""

    @patch("slack_archiver.outputs.gmail_output.build")
    @patch("slack_archiver.outputs.gmail_output.GmailOutput._get_credentials")
    def test_send_calls_gmail_api(
        self, mock_get_creds: Mock, mock_build: Mock
    ) -> None:
        """test that send() calls gmail api."""
        # mock credentials
        mock_creds = Mock()
        mock_get_creds.return_value = mock_creds

        # mock gmail api service
        mock_service = MagicMock()
        mock_build.return_value = mock_service

        output = GmailOutput(
            recipient_email="recipient@example.com",
            sender_email="sender@example.com"
        )

        message = ProcessedMessage(
            timestamp="2024-11-24T10:30:00",
            channel_name="general",
            user_name="the boss",
            text="Hey important message",
        )

        output.send(message)

        # verify gmail api was called correctly
        mock_build.assert_called_once_with('gmail', 'v1', credentials=mock_creds)
        mock_service.users().messages().send.assert_called_once()
        mock_service.users().messages().send().execute.assert_called_once()

    @patch("slack_archiver.outputs.gmail_output.build")
    @patch("slack_archiver.outputs.gmail_output.base64.urlsafe_b64encode")
    @patch("slack_archiver.outputs.gmail_output.GmailOutput._get_credentials")
    def test_send_uses_built_message(
        self, mock_get_creds: Mock, mock_b64encode: Mock, mock_build: Mock
    ) -> None:
        """test that send() uses the message built by _build_email."""
        # mock credentials
        mock_creds = Mock()
        mock_get_creds.return_value = mock_creds

        # mock base64 encoding
        mock_b64encode.return_value.decode.return_value = "encoded_message"

        # mock gmail api service
        mock_service = MagicMock()
        mock_build.return_value = mock_service

        output = GmailOutput(
            recipient_email="recipient@example.com",
            sender_email="sender@example.com"
        )

        message = ProcessedMessage(
            timestamp="2024-11-24T10:30:00",
            channel_name="general",
            user_name="the boss",
            text="Hey important message",
        )

        output.send(message)

        # verify the message was encoded and sent
        mock_b64encode.assert_called_once()

        # verify send was called with the encoded message
        call_kwargs = mock_service.users().messages().send.call_args[1]
        assert call_kwargs['body'] == {'raw': 'encoded_message'}
