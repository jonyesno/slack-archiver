"""gmail api output handler."""

import base64
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from slack_archiver.models import ProcessedMessage
from slack_archiver.outputs.base import OutputHandler

import logging
logger = logging.getLogger(__name__)

# if modifying these scopes, delete token.json
SCOPES = ["https://www.googleapis.com/auth/gmail.send"]

class GmailOutput(OutputHandler):
    """outputs processed messages via gmail api with oauth authentication."""

    def __init__(
        self, recipient_email: str, sender_email: str, credentials_file: str = "credentials.json"
    ) -> None:
        """initialize the gmail output handler.

        args:
            recipient_email: email address to send messages to
            credentials_file: path to oauth credentials json file
        """
        self.recipient_email = recipient_email
        self.sender_email = sender_email
        self.credentials_file = credentials_file
        self.creds = self._get_credentials()

    def _get_credentials(self) -> Credentials:
        """get or refresh oauth credentials.

        returns:
            valid google oauth credentials
        """
        token_file = Path("token.json")
        creds = None

        # load saved credentials
        if token_file.exists():
            creds = Credentials.from_authorized_user_file(str(token_file), SCOPES)

        # if no valid credentials, authenticate
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                # refresh expired token
                creds.refresh(Request())
            else:
                # first-time authentication (local browser flow)
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, SCOPES
                )
                creds = flow.run_local_server(port=0)

            # save credentials for next run
            with open(token_file, "w") as token:
                token.write(creds.to_json())

        return creds

    def _build_email(self, message: ProcessedMessage) -> MIMEMultipart:
        """build email message from processed slack message.

        args:
            message: processed slack message

        returns:
            constructed email message
        """
        summary = message.text.split("\n")[0]

        msg = MIMEMultipart()
        msg["From"] = self.sender_email
        msg["To"] = self.recipient_email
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

    def send(self, message: ProcessedMessage) -> None:
        """send the message via gmail api.

        args:
            message: processed message to send
        """
        msg = self._build_email(message)

        # send via gmail api with oauth
        service = build('gmail', 'v1', credentials=self.creds)

        # encode message for gmail api
        raw_message = base64.urlsafe_b64encode(msg.as_bytes()).decode('utf-8')
        body = {'raw': raw_message}

        # send the message
        service.users().messages().send(userId='me', body=body).execute()

        logger.debug("sent mail")
