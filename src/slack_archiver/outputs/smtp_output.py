import logging
import smtplib

from slack_archiver.models import ProcessedMessage
from slack_archiver.outputs.base import OutputHandler
from slack_archiver.outputs.email_builder import build_email

logger = logging.getLogger(__name__)

class SmtpOutput(OutputHandler):
    """outputs processed messages via smtp email."""
    def __init__(self, recipient_email: str,
                 sender_email: str,
                 smtp_host: str,
                 smtp_port: int,
                 smtp_username: str,
                 smtp_password: str,
                 use_starttls: bool = False):
        self.recipient_email = recipient_email
        self.sender_email = sender_email
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.smtp_username = smtp_username
        self.smtp_password = smtp_password
        self.use_starttls = use_starttls

    def send(self, message: ProcessedMessage) -> None:
        msg = build_email(sender_email=self.sender_email, recipient_email=self.recipient_email, message=message)

        try:
            if self.use_starttls:
                with smtplib.SMTP(host=self.smtp_host, port=self.smtp_port) as smtp:
                    smtp.starttls()
                    smtp.login(self.smtp_username, self.smtp_password)
                    smtp.send_message(msg)
            else:
                with smtplib.SMTP_SSL(host=self.smtp_host, port=self.smtp_port) as smtp:
                    smtp.login(self.smtp_username, self.smtp_password)
                    smtp.send_message(msg)

            logger.debug("sent smtp mail")

        except Exception as e:
            logger.error(f"failed to send email: {e}", exc_info=True)
            raise

