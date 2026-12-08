
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


# Locate this server's directory
BASE_DIR = Path(__file__).resolve().parent

# OAuth files
CREDENTIALS_FILE = BASE_DIR / "credentials.json"
TOKEN_FILE = BASE_DIR / "token.json"

# Read-only Google Drive permission
SCOPES = [
    "https://www.googleapis.com/auth/drive.readonly"
]


def get_drive_service():
    """Authenticate and return the Google Drive API service."""

    credentials = None

    # Load an existing token if available
    if TOKEN_FILE.exists():
        credentials = Credentials.from_authorized_user_file(
            str(TOKEN_FILE),
            SCOPES
        )

    # Refresh expired credentials or request new authorization
    if not credentials or not credentials.valid:

        if credentials and credentials.expired and credentials.refresh_token:
            credentials.refresh(Request())

        else:
            if not CREDENTIALS_FILE.exists():
                raise FileNotFoundError(
                    f"OAuth credentials not found: {CREDENTIALS_FILE}"
                )

            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_FILE),
                SCOPES
            )

            credentials = flow.run_local_server(port=0)

        # Save the Drive-specific token
        TOKEN_FILE.write_text(credentials.to_json(), encoding="utf-8")

    # Build the Google Drive API client
    return build(
        "drive",
        "v3",
        credentials=credentials
    )
