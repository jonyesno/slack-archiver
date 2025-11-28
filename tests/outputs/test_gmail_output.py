"""tests for gmail output handler."""

from email.mime.multipart import MIMEMultipart
from unittest.mock import MagicMock, Mock, patch

import pytest

from slack_archiver.models import ProcessedMessage
from slack_archiver.outputs.gmail_output import GmailOutput
from slack_archiver.outputs.email_builder import build_email


class TestGmailOutput:
    """tests for gmail output."""

    @patch("slack_archiver.outputs.gmail_output.GmailOutput._get_credentials")
    def test_build_email_subject(self, mock_get_creds: Mock) -> None:
        """test email subject format."""
        # mock credentials to avoid oauth
        mock_get_creds.return_value = Mock()

        output = GmailOutput(recipient_email="test@example.com", sender_email="test@example.com")

        message = ProcessedMessage(
            timestamp="2024-11-24T10:30:00",
            channel_name="general",
            user_name="the boss",
            text="First line\nSecond line",
        )

        email = build_email(recipient_email="test@example.com", sender_email="test@example.com", message=message)

        # check subject contains channel, user, and first line
        assert email["Subject"] == "[#general] the boss: First line"

    @patch("slack_archiver.outputs.gmail_output.GmailOutput._get_credentials")
    def test_build_email_subject_single_line(self, mock_get_creds: Mock) -> None:
        """test email subject with single line message."""
        mock_get_creds.return_value = Mock()

        output = GmailOutput(recipient_email="test@example.com", sender_email="test@example.com")

        message = ProcessedMessage(
            timestamp="2024-11-24T10:30:00",
            channel_name="random",
            user_name="bob",
            text="Single line message",
        )

        email = build_email(recipient_email="test@example.com", sender_email="test@example.com", message=message)

        assert email["Subject"] == "[#random] bob: Single line message"

    @patch("slack_archiver.outputs.gmail_output.GmailOutput._get_credentials")
    def test_build_email_headers(self, mock_get_creds: Mock) -> None:
        """test email headers are set correctly."""
        mock_get_creds.return_value = Mock()

        output = GmailOutput(recipient_email="recipient@example.com", sender_email="sender@example.com")

        message = ProcessedMessage(
            timestamp="2024-11-24T10:30:00",
            channel_name="general",
            user_name="the boss",
            text="Hey important message",
        )

        email = build_email(recipient_email="recipient@example.com", sender_email="sender@example.com", message=message)

        assert email["From"] == "sender@example.com"
        assert email["To"] == "recipient@example.com"

    @patch("slack_archiver.outputs.gmail_output.GmailOutput._get_credentials")
    def test_build_email_body_contains_message_details(
        self, mock_get_creds: Mock
    ) -> None:
        """test email body contains all message details."""
        mock_get_creds.return_value = Mock()

        output = GmailOutput(recipient_email="test@example.com", sender_email="test@example.com")

        message = ProcessedMessage(
            timestamp="2024-11-24T10:30:00",
            channel_name="general",
            user_name="the boss",
            text="Important message",
        )

        email = build_email(recipient_email="test@example.com", sender_email="test@example.com", message=message)

        # get the body from the email
        body = email.get_payload()[0].get_payload()

        # verify all details are in body
        assert "#general" in body
        assert "the boss" in body
        assert "2024-11-24T10:30:00" in body
        assert "Important message" in body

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
