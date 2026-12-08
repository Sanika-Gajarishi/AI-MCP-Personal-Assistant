
from contextlib import asynccontextmanager

from mcp import Client, StdioServerParameters


class MCPClientManager:
    """Manages an MCP client connection to one server."""

    def __init__(self, server_params: StdioServerParameters):
        self.server_params = server_params
        self._client = None

    @asynccontextmanager
    async def connect(self):
        """Open an MCP connection and manage its lifecycle."""

        async with Client(self.server_params) as client:
            self._client = client

            try:
                yield self
            finally:
                self._client = None

    def _get_client(self):
        """Ensure that the client is connected."""

        if self._client is None:
            raise RuntimeError(
                "MCP client is not connected. Use 'async with manager.connect()'."
            )

        return self._client

    async def list_tools(self):
        """Discover tools exposed by the connected MCP server."""

        client = self._get_client()
        result = await client.list_tools()

        return result.tools

    async def call_tool(self, tool_name: str, arguments: dict):
        """Execute a tool on the connected MCP server."""

        client = self._get_client()

        return await client.call_tool(
            tool_name,
            arguments
        )
