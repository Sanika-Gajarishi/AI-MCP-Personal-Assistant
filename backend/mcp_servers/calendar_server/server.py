from pathlib import Path
import sys

# Add the project root to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from mcp.server import MCPServer

from backend.mcp_servers.calendar_server.calendar_service import CalendarService


# Create our MCP server
mcp = MCPServer("Google Calendar MCP Server")

_calendar_service = None


def get_calendar():
    """Create the Calendar service only when it is first needed."""
    global _calendar_service

    if _calendar_service is None:
        _calendar_service = CalendarService()

    return _calendar_service


@mcp.tool()
def list_events(
    max_results: int = 10,
    time_min: str | None = None,
    time_max: str | None = None,
) -> list[dict]:
    """
    List upcoming Google Calendar events.

    Args:
        max_results: Maximum number of events to return (1-50).
        time_min: Optional start time in RFC3339 format.
        time_max: Optional end time in RFC3339 format.
    """
    return get_calendar().list_events(
        max_results=max_results,
        time_min=time_min,
        time_max=time_max,
    )


@mcp.tool()
def get_event(event_id: str) -> dict:
    """
    Retrieve one Google Calendar event using its event ID.
    """
    if not event_id.strip():
        raise ValueError("event_id cannot be empty.")

    return get_calendar().get_event(event_id)


if __name__ == "__main__":
    mcp.run()
