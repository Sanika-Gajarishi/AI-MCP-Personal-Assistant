
from google.genai import types


def convert_mcp_tools_to_gemini(mcp_tools: dict):
    """
    Convert tools discovered from MCP servers into
    Gemini function declarations.

    Returns:
        gemini_tool: Tool containing all function declarations.
        tool_routes: Mapping of function names to MCP servers.
    """

    declarations = []
    tool_routes = {}

    for server_name, tools in mcp_tools.items():

        for tool in tools:
            tool_name = tool["name"]

            # Prevent ambiguous tool names across servers
            if tool_name in tool_routes:
                raise ValueError(
                    f"Duplicate MCP tool name found: {tool_name}"
                )

            declaration = types.FunctionDeclaration(
                name=tool_name,
                description=tool.get("description") or "",
                parameters_json_schema=tool["input_schema"],
            )

            declarations.append(declaration)

            # Remember which MCP server owns this tool
            tool_routes[tool_name] = server_name

    gemini_tool = types.Tool(
        function_declarations=declarations
    )

    return gemini_tool, tool_routes
