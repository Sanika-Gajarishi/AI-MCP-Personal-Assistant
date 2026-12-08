
from pathlib import Path
import sys

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from mcp.server import MCPServer
from backend.mcp_servers.drive_server.drive_service import GoogleDriveService


# Create Drive MCP server
mcp = MCPServer("Google Drive MCP Server")

# Lazy initialization
_drive_service = None


def get_drive():
    global _drive_service

    if _drive_service is None:
        _drive_service = GoogleDriveService()

    return _drive_service


@mcp.tool()
def search_files(query: str, max_results: int = 10) -> list[dict]:
    """Search Google Drive files by name."""

    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    if not 1 <= max_results <= 50:
        raise ValueError("max_results must be between 1 and 50.")

    drive = get_drive()

    return drive.search_files(
        query=query,
        max_results=max_results
    )


@mcp.tool()
def get_file_details(file_id: str) -> dict:
    """Retrieve metadata for a Google Drive file."""

    if not file_id.strip():
        raise ValueError("file_id cannot be empty.")

    drive = get_drive()

    return drive.get_file_details(file_id)

@mcp.tool()
def read_file(file_id: str) -> dict:
    """Read text content from a supported Google Drive file."""

    if not file_id.strip():
        raise ValueError("file_id cannot be empty.")

    return get_drive().read_file(file_id)

if __name__ == "__main__":
    mcp.run()
