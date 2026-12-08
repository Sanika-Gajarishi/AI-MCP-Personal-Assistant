
from contextlib import AsyncExitStack, asynccontextmanager

from mcp import StdioServerParameters

from backend.mcp_clients.client_manager import MCPClientManager


class MultiServerMCPManager:
    """Manage connections to multiple MCP servers."""

    def __init__(self, server_configs: dict):
        self.server_configs = server_configs
        self.managers = {}

    @asynccontextmanager
    async def connect_all(self):
        """Connect to all configured MCP servers."""

        async with AsyncExitStack() as stack:

            try:
                for server_name, server_params in self.server_configs.items():

                    print(f"Connecting to {server_name} MCP server...")

                    manager = MCPClientManager(server_params)

                    await stack.enter_async_context(manager.connect())

                    self.managers[server_name] = manager

                    print(f"{server_name} MCP server connected successfully.")

                yield self

            finally:
                self.managers.clear()

    async def list_all_tools(self):
        """Discover tools from all connected MCP servers."""

        all_tools = {}

        for server_name, manager in self.managers.items():

            tools = await manager.list_tools()

            all_tools[server_name] = [
                {
                    "name": tool.name,
                    "description": tool.description or "",
                    "input_schema": tool.input_schema
                }
                for tool in tools
            ]

        return all_tools

    async def call_tool(
        self,
        server_name: str,
        tool_name: str,
        arguments: dict
    ):
        """Call a tool on a specifically selected MCP server."""

        if server_name not in self.managers:

            raise ValueError(
                f"MCP server '{server_name}' is not connected."
            )

        manager = self.managers[server_name]

        return await manager.call_tool(
            tool_name,
            arguments
        )
