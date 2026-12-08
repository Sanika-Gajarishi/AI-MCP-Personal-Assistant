
from backend.mcp_servers.tasks_server.auth import get_tasks_service


class GoogleTasksService:
    """Handles Google Tasks API operations."""

    def __init__(self):
        self.service = get_tasks_service()

    def get_task_lists(self):
        """Retrieve available Google task lists."""

        response = self.service.tasklists().list(
            maxResults=100
        ).execute()

        return [
            {
                "id": task_list["id"],
                "title": task_list["title"]
            }
            for task_list in response.get("items", [])
        ]

    def list_tasks(self, tasklist_id="@default"):
        """Retrieve tasks from a task list."""

        response = self.service.tasks().list(
            tasklist=tasklist_id,
            showCompleted=True,
            showHidden=True,
            maxResults=100
        ).execute()

        return [
            {
                "id": task["id"],
                "title": task.get("title", ""),
                "notes": task.get("notes", ""),
                "status": task.get("status", ""),
                "due": task.get("due"),
                "completed": task.get("completed")
            }
            for task in response.get("items", [])
        ]

    def create_task(
        self,
        title: str,
        notes: str = "",
        due: str | None = None,
        tasklist_id: str = "@default"
    ):
        """Create a new task."""

        task_body = {
            "title": title,
            "notes": notes
        }

        if due:
            task_body["due"] = due

        task = self.service.tasks().insert(
            tasklist=tasklist_id,
            body=task_body
        ).execute()

        return {
            "id": task["id"],
            "title": task.get("title", ""),
            "status": task.get("status", ""),
            "due": task.get("due")
        }

    def complete_task(
        self,
        task_id: str,
        tasklist_id: str = "@default"
    ):
        """Mark a task as completed."""

        task = self.service.tasks().get(
            tasklist=tasklist_id,
            task=task_id
        ).execute()

        task["status"] = "completed"

        updated_task = self.service.tasks().update(
            tasklist=tasklist_id,
            task=task_id,
            body=task
        ).execute()

        return {
            "id": updated_task["id"],
            "title": updated_task.get("title", ""),
            "status": updated_task.get("status", "")
        }

    def delete_task(
        self,
        task_id: str,
        tasklist_id: str = "@default"
    ):
        """Delete a task."""

        self.service.tasks().delete(
            tasklist=tasklist_id,
            task=task_id
        ).execute()

        return {
            "success": True,
            "message": "Task deleted successfully."
        }
