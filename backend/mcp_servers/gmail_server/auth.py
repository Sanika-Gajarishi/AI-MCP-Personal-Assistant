
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


# Gmail read-only permission
# Gmail read and draft creation permissions
SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.compose"
]

# Paths relative to this Python file
BASE_DIR = Path(__file__).resolve().parent
CREDENTIALS_FILE = BASE_DIR / "credentials.json"
TOKEN_FILE = BASE_DIR / "token.json"


def get_gmail_service():
    """Authenticate with Google and return a Gmail API service."""

    credentials = None

    # Step 1: Check whether an existing token is available
    if TOKEN_FILE.exists():
        credentials = Credentials.from_authorized_user_file(
            str(TOKEN_FILE),
            SCOPES
        )

    # Step 2: Refresh an expired token if possible
    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())

    # Step 3: Start OAuth if no valid credentials exist
    if not credentials or not credentials.valid:
        if not CREDENTIALS_FILE.exists():
            raise FileNotFoundError(
                "Google credentials.json was not found."
            )

        flow = InstalledAppFlow.from_client_secrets_file(
            str(CREDENTIALS_FILE),
            SCOPES
        )

        credentials = flow.run_local_server(port=0)

    # Step 4: Save the authorization token locally
    TOKEN_FILE.write_text(credentials.to_json(), encoding="utf-8")

    # Step 5: Build the Gmail API service
    service = build("gmail", "v1", credentials=credentials)

    return service
