from slack_archiver.outputs.email_builder import build_email
from slack_archiver.models import ProcessedMessage


class TestEmailBuilder:
    def test_build_email_subject(self) -> None:
        """test email subject format."""

        message = ProcessedMessage(
            timestamp="2024-11-24T10:30:00",
            channel_name="general",
            user_name="the boss",
            text="First line\nSecond line",
        )

        email = build_email(recipient_email="test@example.com", sender_email="test@example.com", message=message)

        # check subject contains channel, user, and first line
        assert email["Subject"] == "[#general] the boss: First line"

    def test_build_email_subject_single_line(self) -> None:
        """test email subject with single line message."""

        message = ProcessedMessage(
            timestamp="2024-11-24T10:30:00",
            channel_name="random",
            user_name="bob",
            text="Single line message",
        )

        email = build_email(recipient_email="test@example.com", sender_email="test@example.com", message=message)

        assert email["Subject"] == "[#random] bob: Single line message"

    def test_build_email_headers(self) -> None:
        """test email headers are set correctly."""

        message = ProcessedMessage(
            timestamp="2024-11-24T10:30:00",
            channel_name="general",
            user_name="the boss",
            text="Hey important message",
        )

        email = build_email(recipient_email="recipient@example.com", sender_email="sender@example.com", message=message)

        assert email["From"] == "sender@example.com"
        assert email["To"] == "recipient@example.com"

    def test_build_email_body_contains_message_details(
        self
    ) -> None:
        """test email body contains all message details."""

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


