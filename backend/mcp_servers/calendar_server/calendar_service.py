
from datetime import datetime, timezone

from backend.mcp_servers.calendar_server.auth import get_calendar_service


class CalendarService:
    def __init__(self):
        self.service = get_calendar_service()

    def list_events(
        self,
        max_results: int = 10,
        time_min: str | None = None,
        time_max: str | None = None,
    ) -> list[dict]:

        if not 1 <= max_results <= 50:
            raise ValueError("max_results must be between 1 and 50.")

        # If no start time is provided, use the current UTC time.
        if time_min is None:
            time_min = (
                datetime.now(timezone.utc)
                .isoformat()
                .replace("+00:00", "Z")
            )

        # Ask Google Calendar for events.
        response = self.service.events().list(
            calendarId="primary",
            timeMin=time_min,
            timeMax=time_max,
            maxResults=max_results,
            singleEvents=True,
            orderBy="startTime",
        ).execute()

        events = []

        for event in response.get("items", []):
            start = event.get("start", {})
            end = event.get("end", {})

            events.append({
                "event_id": event.get("id"),
                "summary": event.get("summary", "Untitled event"),
                "start": start.get("dateTime", start.get("date")),
                "end": end.get("dateTime", end.get("date")),
                "status": event.get("status"),
            })

        return events

    def get_event(self, event_id: str) -> dict:
        if not event_id.strip():
            raise ValueError("event_id cannot be empty.")

        event = self.service.events().get(
            calendarId="primary",
            eventId=event_id,
        ).execute()

        start = event.get("start", {})
        end = event.get("end", {})

        return {
            "event_id": event.get("id"),
            "summary": event.get("summary", "Untitled event"),
            "start": start.get("dateTime", start.get("date")),
            "end": end.get("dateTime", end.get("date")),
            "status": event.get("status"),
        }
