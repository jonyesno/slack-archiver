"""tests for gmail output handler."""

from email.mime.multipart import MIMEMultipart
from unittest.mock import MagicMock, Mock, patch

import pytest

from slack_archiver.models import ProcessedMessage
from slack_archiver.outputs.gmail_output import GmailOutput


class TestGmailOutput:
    """tests for gmail output."""

    @patch("slack_archiver.outputs.gmail_output.GmailOutput._get_credentials")
    def test_build_email_subject(self, mock_get_creds: Mock) -> None:
        """test email subject format."""
        # mock credentials to avoid oauth
        mock_get_creds.return_value = Mock()

        output = GmailOutput(recipient_email="test@example.com")

        message = ProcessedMessage(
            timestamp="2024-11-24T10:30:00",
            channel_name="general",
            user_name="the boss",
            text="First line\nSecond line",
        )

        email = output._build_email(message)

        # check subject contains channel, user, and first line
        assert email["Subject"] == "[#general] the boss: First line"

    @patch("slack_archiver.outputs.gmail_output.GmailOutput._get_credentials")
    def test_build_email_subject_single_line(self, mock_get_creds: Mock) -> None:
        """test email subject with single line message."""
        mock_get_creds.return_value = Mock()

        output = GmailOutput(recipient_email="test@example.com")

        message = ProcessedMessage(
            timestamp="2024-11-24T10:30:00",
            channel_name="random",
            user_name="bob",
            text="Single line message",
        )

        email = output._build_email(message)

        assert email["Subject"] == "[#random] bob: Single line message"

    @patch("slack_archiver.outputs.gmail_output.GmailOutput._get_credentials")
    def test_build_email_headers(self, mock_get_creds: Mock) -> None:
        """test email headers are set correctly."""
        mock_get_creds.return_value = Mock()

        output = GmailOutput(recipient_email="recipient@example.com")

        message = ProcessedMessage(
            timestamp="2024-11-24T10:30:00",
            channel_name="general",
            user_name="the boss",
            text="Hey important message",
        )

        email = output._build_email(message)

        assert email["From"] == "me"
        assert email["To"] == "recipient@example.com"

    @patch("slack_archiver.outputs.gmail_output.GmailOutput._get_credentials")
    def test_build_email_body_contains_message_details(
        self, mock_get_creds: Mock
    ) -> None:
        """test email body contains all message details."""
        mock_get_creds.return_value = Mock()

        output = GmailOutput(recipient_email="test@example.com")

        message = ProcessedMessage(
            timestamp="2024-11-24T10:30:00",
            channel_name="general",
            user_name="the boss",
            text="Important message",
        )

        email = output._build_email(message)

        # get the body from the email
        body = email.get_payload()[0].get_payload()

        # verify all details are in body
        assert "#general" in body
        assert "the boss" in body
        assert "2024-11-24T10:30:00" in body
        assert "Important message" in body

    @patch("slack_archiver.outputs.gmail_output.smtplib.SMTP_SSL")
    @patch("slack_archiver.outputs.gmail_output.GmailOutput._get_credentials")
    def test_send_calls_smtp_methods(
        self, mock_get_creds: Mock, mock_smtp_class: Mock
    ) -> None:
        """test that send() calls smtp login and send_message."""
        # mock credentials
        mock_creds = Mock()
        mock_creds.client_id = "test-client-id"
        mock_creds.token = "test-token"
        mock_get_creds.return_value = mock_creds

        # mock smtp connection
        mock_smtp = MagicMock()
        mock_smtp_class.return_value.__enter__.return_value = mock_smtp

        output = GmailOutput(recipient_email="test@example.com")

        message = ProcessedMessage(
            timestamp="2024-11-24T10:30:00",
            channel_name="general",
            user_name="the boss",
            text="Hey important message",
        )

        output.send(message)

        # verify smtp was called correctly
        mock_smtp_class.assert_called_once_with("smtp.gmail.com", 465)
        mock_smtp.login.assert_called_once_with("test-client-id", "test-token")
        mock_smtp.send_message.assert_called_once()

        # verify the message passed to send_message has correct recipient
        sent_msg = mock_smtp.send_message.call_args[0][0]
        assert sent_msg["To"] == "test@example.com"

    @patch("slack_archiver.outputs.gmail_output.smtplib.SMTP_SSL")
    @patch("slack_archiver.outputs.gmail_output.GmailOutput._get_credentials")
    def test_send_uses_built_message(
        self, mock_get_creds: Mock, mock_smtp_class: Mock
    ) -> None:
        """test that send() uses the message built by _build_email."""
        # mock credentials
        mock_creds = Mock()
        mock_creds.client_id = "test-client-id"
        mock_creds.token = "test-token"
        mock_get_creds.return_value = mock_creds

        # mock smtp connection
        mock_smtp = MagicMock()
        mock_smtp_class.return_value.__enter__.return_value = mock_smtp

        output = GmailOutput(recipient_email="test@example.com")

        message = ProcessedMessage(
            timestamp="2024-11-24T10:30:00",
            channel_name="general",
            user_name="the boss",
            text="Hey important message",
        )

        output.send(message)

        # get the sent message
        sent_msg = mock_smtp.send_message.call_args[0][0]

        # verify it has the expected subject format
        assert sent_msg["Subject"] == "[#general] the boss: Hey important message"
        assert sent_msg["From"] == "me"
        assert sent_msg["To"] == "test@example.com"
