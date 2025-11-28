"""tests for smtp output handler."""

import datetime
from unittest.mock import MagicMock, Mock, patch

import pytest

from slack_archiver.models import ProcessedMessage
from slack_archiver.outputs.smtp_output import SmtpOutput


class TestSmtpOutput:
    """tests for smtp output."""

    @patch("slack_archiver.outputs.smtp_output.smtplib.SMTP")
    @patch("slack_archiver.outputs.smtp_output.build_email")
    def test_send_with_starttls(self, mock_build_email: Mock, mock_smtp_class: Mock) -> None:
        """test sending email with STARTTLS."""
        # mock email builder
        mock_email = MagicMock()
        mock_build_email.return_value = mock_email

        # mock smtp connection
        mock_smtp = MagicMock()
        mock_smtp_class.return_value.__enter__.return_value = mock_smtp

        output = SmtpOutput(
            recipient_email="recipient@example.com",
            sender_email="sender@example.com",
            smtp_host="smtp.example.com",
            smtp_port=587,
            smtp_username="user@example.com",
            smtp_password="password123",
            use_starttls=True
        )

        message = ProcessedMessage(
            timestamp="2024-11-24T10:30:00",
            channel_name="general",
            user_name="alice",
            text="test message"
        )

        output.send(message)

        # verify SMTP connection was created with correct host/port
        mock_smtp_class.assert_called_once_with(host="smtp.example.com", port=587)

        # verify STARTTLS was called (for TLS mode)
        mock_smtp.starttls.assert_called_once()

        # verify login was called with correct credentials
        mock_smtp.login.assert_called_once_with("user@example.com", "password123")

        # verify email was sent
        mock_smtp.send_message.assert_called_once_with(mock_email)

        # verify email was built correctly (using keyword args)
        mock_build_email.assert_called_once_with(
            sender_email="sender@example.com",
            recipient_email="recipient@example.com",
            message=message
        )

    @patch("slack_archiver.outputs.smtp_output.smtplib.SMTP_SSL")
    @patch("slack_archiver.outputs.smtp_output.build_email")
    def test_send_with_ssl(self, mock_build_email: Mock, mock_smtp_ssl_class: Mock) -> None:
        """test sending email with SSL (no STARTTLS)."""
        # mock email builder
        mock_email = MagicMock()
        mock_build_email.return_value = mock_email

        # mock smtp_ssl connection
        mock_smtp = MagicMock()
        mock_smtp_ssl_class.return_value.__enter__.return_value = mock_smtp

        output = SmtpOutput(
            recipient_email="recipient@example.com",
            sender_email="sender@example.com",
            smtp_host="smtp.example.com",
            smtp_port=465,
            smtp_username="user@example.com",
            smtp_password="password123",
            use_starttls=False
        )

        message = ProcessedMessage(
            timestamp="2024-11-24T10:30:00",
            channel_name="general",
            user_name="alice",
            text="test message"
        )

        output.send(message)

        # verify SMTP_SSL connection was created with correct host/port
        mock_smtp_ssl_class.assert_called_once_with(host="smtp.example.com", port=465)

        # verify STARTTLS was NOT called (SSL mode doesn't use it)
        assert not hasattr(mock_smtp, 'starttls') or mock_smtp.starttls.call_count == 0

        # verify login was called with correct credentials
        mock_smtp.login.assert_called_once_with("user@example.com", "password123")

        # verify email was sent
        mock_smtp.send_message.assert_called_once_with(mock_email)

    @patch("slack_archiver.outputs.smtp_output.smtplib.SMTP")
    @patch("slack_archiver.outputs.smtp_output.build_email")
    def test_send_handles_exception(
        self, mock_build_email: Mock, mock_smtp_class: Mock
    ) -> None:
        """test that send re-raises exceptions."""
        # mock email builder
        mock_email = MagicMock()
        mock_build_email.return_value = mock_email

        # mock smtp to raise exception
        mock_smtp = MagicMock()
        mock_smtp.login.side_effect = Exception("Connection failed")
        mock_smtp_class.return_value.__enter__.return_value = mock_smtp

        output = SmtpOutput(
            recipient_email="recipient@example.com",
            sender_email="sender@example.com",
            smtp_host="smtp.example.com",
            smtp_port=587,
            smtp_username="user@example.com",
            smtp_password="password123",
            use_starttls=True
        )

        message = ProcessedMessage(
            timestamp="2024-11-24T10:30:00",
            channel_name="general",
            user_name="alice",
            text="test message"
        )

        # verify exception is raised
        with pytest.raises(Exception, match="Connection failed"):
            output.send(message)

    @patch("slack_archiver.outputs.smtp_output.smtplib.SMTP")
    @patch("slack_archiver.outputs.smtp_output.build_email")
    def test_send_with_multiline_message(
        self, mock_build_email: Mock, mock_smtp_class: Mock
    ) -> None:
        """test sending email with multi-line message."""
        # mock email builder
        mock_email = MagicMock()
        mock_build_email.return_value = mock_email

        # mock smtp connection
        mock_smtp = MagicMock()
        mock_smtp_class.return_value.__enter__.return_value = mock_smtp

        output = SmtpOutput(
            recipient_email="recipient@example.com",
            sender_email="sender@example.com",
            smtp_host="smtp.example.com",
            smtp_port=587,
            smtp_username="user@example.com",
            smtp_password="password123",
            use_starttls=True
        )

        message = ProcessedMessage(
            timestamp="2024-11-24T10:30:00",
            channel_name="general",
            user_name="alice",
            text="First line\nSecond line\nThird line"
        )

        output.send(message)

        # verify email builder was called with the full multiline message
        mock_build_email.assert_called_once_with(
            sender_email="sender@example.com",
            recipient_email="recipient@example.com",
            message=message
        )

        # verify send was called
        mock_smtp.send_message.assert_called_once()
