
from pathlib import Path
import sys

# Add the project root to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from mcp.server import MCPServer

from backend.mcp_servers.gmail_server.gmail_service import GmailService


# Create the MCP server
mcp = MCPServer("Gmail MCP Server")

# Initialize the Gmail service only when a tool is first called
_gmail_service = None


def get_gmail():
    global _gmail_service

    if _gmail_service is None:
        _gmail_service = GmailService()

    return _gmail_service


@mcp.tool()
def search_emails(query: str, max_results: int = 10) -> list[dict]:
    """
    Search the user's Gmail inbox using Gmail search syntax.

    Examples:
    - from:google.com
    - is:unread
    - subject:interview
    - newer_than:7d
    """

    if not 1 <= max_results <= 50:
        raise ValueError("max_results must be between 1 and 50.")

    gmail = get_gmail()

    return gmail.search_emails(
        query=query,
        max_results=max_results
    )


@mcp.tool()
def get_email(message_id: str) -> dict:
    """
    Retrieve an email's sender, recipient, subject, date and body
    using its Gmail message ID.
    """

    if not message_id.strip():
        raise ValueError("message_id cannot be empty.")

    gmail = get_gmail()

    return gmail.get_email(message_id)


@mcp.tool()
def create_draft(to: str, subject: str, body: str) -> dict:
    """
    Create an email draft in Gmail.
    This saves the email in Drafts without sending it.
    """

    if not to.strip():
        raise ValueError("Recipient email cannot be empty.")

    if not subject.strip():
        raise ValueError("Email subject cannot be empty.")

    if not body.strip():
        raise ValueError("Email body cannot be empty.")

    gmail = get_gmail()

    return gmail.create_draft(
        to=to,
        subject=subject,
        body=body
    )


@mcp.tool()
def list_drafts(max_results: int = 10) -> list[dict]:
    """
    List email drafts saved in the user's Gmail account.
    Returns recipient, subject, date and body for each draft.
    """

    if not 1 <= max_results <= 50:
        raise ValueError("max_results must be between 1 and 50.")

    gmail = get_gmail()

    return gmail.list_drafts(max_results=max_results)



if __name__ == "__main__":
    mcp.run()
