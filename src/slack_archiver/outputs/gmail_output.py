import base64
import logging
from pathlib import Path
from typing import cast

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from slack_archiver.models import ProcessedMessage
from slack_archiver.outputs.base import OutputHandler
from slack_archiver.outputs.email_builder import build_email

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
                creds = cast(Credentials, flow.run_local_server(port=0))

            # save credentials for next run
            with open(token_file, "w") as token:
                token.write(creds.to_json())

        assert creds is not None
        return creds

    def send(self, message: ProcessedMessage) -> None:
        """send the message via gmail api.

        args:
            message: processed message to send
        """
        msg = build_email(sender_email=self.sender_email, recipient_email=self.recipient_email, message=message)

        # send via gmail api with oauth
        service = build('gmail', 'v1', credentials=self.creds)

        # encode message for gmail api
        raw_message = base64.urlsafe_b64encode(msg.as_bytes()).decode('utf-8')
        body = {'raw': raw_message}

        # send the message
        service.users().messages().send(userId='me', body=body).execute()

        logger.debug("sent gmail mail")
