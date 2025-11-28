from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from slack_archiver.models import ProcessedMessage


def build_email(sender_email: str, recipient_email: str, message: ProcessedMessage) -> MIMEMultipart:
    """build email message from processed slack message.

    args:
        message: processed slack message

    returns:
        constructed email message
    """
    summary = message.text.split("\n")[0]

    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = recipient_email
    msg["Subject"] = f"[#{message.channel_name}] {message.user_name}: {summary}"

    # email body
    body = f"""Archived from Slack:

Channel: #{message.channel_name}
User: {message.user_name}
Time: {message.timestamp}

Message:
{message.text}
"""
    msg.attach(MIMEText(body, "plain"))
    return msg

