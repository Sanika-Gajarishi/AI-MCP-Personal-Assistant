
import base64
from email.mime.text import MIMEText
from .auth import get_gmail_service


class GmailService:
    """Handles communication with the Gmail API."""

    def __init__(self):
        self.service = get_gmail_service()

    def search_emails(self, query: str, max_results: int = 10):
        """Search Gmail messages using a Gmail search query."""

        response = (
            self.service.users()
            .messages()
            .list(
                userId="me",
                q=query,
                maxResults=max_results
            )
            .execute()
        )

        messages = response.get("messages", [])

        return [
            {
                "message_id": message["id"],
                "thread_id": message["threadId"]
            }
            for message in messages
        ]

    def get_email(self, message_id: str):
        """Retrieve an email's details using its message ID."""

        message = (
            self.service.users()
            .messages()
            .get(
                userId="me",
                id=message_id,
                format="full"
            )
            .execute()
        )

        headers = message.get("payload", {}).get("headers", [])

        email_headers = {
            header["name"].lower(): header["value"]
            for header in headers
        }

        body = self._extract_body(message.get("payload", {}))

        return {
            "message_id": message["id"],
            "thread_id": message["threadId"],
            "sender": email_headers.get("from", "Unknown"),
            "recipient": email_headers.get("to", "Unknown"),
            "subject": email_headers.get("subject", "No subject"),
            "date": email_headers.get("date", "Unknown"),
            "body": body
        }

    def _extract_body(self, payload):
        """Extract plain-text email content from Gmail MIME payload."""

        mime_type = payload.get("mimeType", "")
        body_data = payload.get("body", {}).get("data")

        if mime_type == "text/plain" and body_data:
            decoded = base64.urlsafe_b64decode(
                body_data + "=" * (-len(body_data) % 4)
            )
            return decoded.decode("utf-8", errors="replace")

        for part in payload.get("parts", []):
            result = self._extract_body(part)

            if result:
                return result

        return ""

    
    def create_draft(
        self,
        to: str,
        subject: str,
        body: str
    ):
        """Create an email draft in Gmail without sending it."""

        # Build the email message.
        message = MIMEText(body, "plain", "utf-8")

        message["to"] = to
        message["subject"] = subject

        # Encode the email using URL-safe Base64.
        encoded_message = base64.urlsafe_b64encode(
            message.as_bytes()
        ).decode("utf-8")

        # Create the Gmail draft.
        draft = (
            self.service.users()
            .drafts()
            .create(
                userId="me",
                body={
                    "message": {
                        "raw": encoded_message
                    }
                }
            )
            .execute()
        )

        return {
            "draft_id": draft["id"],
            "message_id": draft.get("message", {}).get("id"),
            "status": "created",
            "message": "Email draft created successfully. It has not been sent."
        }

    def list_drafts(self, max_results: int = 10):
        """Retrieve drafts saved in Gmail."""

        response = (
            self.service.users()
            .drafts()
            .list(
                userId="me",
                maxResults=max_results
            )
            .execute()
        )

        drafts = response.get("drafts", [])

        results = []

        for draft in drafts:
            message_id = draft.get("message", {}).get("id")

            if message_id:
                email = self.get_email(message_id)

                results.append({
                    "draft_id": draft["id"],
                    "message_id": message_id,
                    "recipient": email["recipient"],
                    "subject": email["subject"],
                    "date": email["date"],
                    "body": email["body"]
                })

        return results

