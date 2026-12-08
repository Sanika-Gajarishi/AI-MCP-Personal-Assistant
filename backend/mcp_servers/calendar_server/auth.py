
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


# Permission to read Google Calendar data
SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]

BASE_DIR = Path(__file__).resolve().parent

CREDENTIALS_FILE = BASE_DIR / "credentials.json"
TOKEN_FILE = BASE_DIR / "token.json"


def get_calendar_service():
    credentials = None

    # Reuse an existing Calendar login if available
    if TOKEN_FILE.exists():
        credentials = Credentials.from_authorized_user_file(
            str(TOKEN_FILE), SCOPES
        )

    # Refresh expired credentials when possible
    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())

    # Start Google OAuth login if no valid credentials exist
    if not credentials or not credentials.valid:
        if not CREDENTIALS_FILE.exists():
            raise FileNotFoundError(
                "Google Calendar credentials.json was not found."
            )

        flow = InstalledAppFlow.from_client_secrets_file(
            str(CREDENTIALS_FILE), SCOPES
        )

        credentials = flow.run_local_server(port=0)

    # Save Calendar authorization separately from Gmail
    TOKEN_FILE.write_text(credentials.to_json(), encoding="utf-8")

    # Build the Google Calendar API service
    return build("calendar", "v3", credentials=credentials)
