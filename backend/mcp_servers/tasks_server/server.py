
from mcp.server import MCPServer

from backend.mcp_servers.tasks_server.tasks_service import GoogleTasksService


server = MCPServer("Google Tasks MCP Server")

tasks_service = GoogleTasksService()


@server.tool()
def get_task_lists() -> list:
    """Get all available Google Tasks lists."""

    return tasks_service.get_task_lists()


@server.tool()
def list_tasks(tasklist_id: str = "@default") -> list:
    """List tasks from a Google Tasks list."""

    return tasks_service.list_tasks(tasklist_id)


@server.tool()
def create_task(
    title: str,
    notes: str = "",
    due: str | None = None,
    tasklist_id: str = "@default"
) -> dict:
    """Create a new Google Task."""

    return tasks_service.create_task(
        title=title,
        notes=notes,
        due=due,
        tasklist_id=tasklist_id
    )


@server.tool()
def complete_task(
    task_id: str,
    tasklist_id: str = "@default"
) -> dict:
    """Mark a Google Task as completed."""

    return tasks_service.complete_task(
        task_id=task_id,
        tasklist_id=tasklist_id
    )


@server.tool()
def delete_task(
    task_id: str,
    tasklist_id: str = "@default"
) -> dict:
    """Delete a Google Task."""

    return tasks_service.delete_task(
        task_id=task_id,
        tasklist_id=tasklist_id
    )


if __name__ == "__main__":
    server.run()
