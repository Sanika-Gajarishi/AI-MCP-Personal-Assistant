
import asyncio

from google.genai import types

from backend.agents.llm_service import LLMService
from backend.agents.tool_adapter import convert_mcp_tools_to_gemini


class AIAssistantAgent:

    def __init__(self):
        self.llm = LLMService()
        self.history = []

    async def _generate_response_with_retry(
        self,
        contents,
        config,
        max_attempts: int = 3
    ):
        """
        Generate a Gemini response with retries for temporary
        service errors and rate limits.
        """

        for attempt in range(max_attempts):

            try:
                response = self.llm.client.models.generate_content(
                    model=self.llm.model_name,
                    contents=contents,
                    config=config,
                )

                return response

            except Exception as error:

                error_message = str(error).upper()

                temporary_error_codes = [
                    "503",
                    "UNAVAILABLE",
                    "429",
                    "RESOURCE_EXHAUSTED",
                    "500",
                    "INTERNAL",
                    "504",
                    "DEADLINE_EXCEEDED",
                ]

                is_temporary = any(
                    code in error_message
                    for code in temporary_error_codes
                )

                # Do not retry permanent errors.
                if not is_temporary:
                    raise

                # Stop after the final attempt.
                if attempt == max_attempts - 1:
                    raise

                # Exponential backoff: 2 seconds, then 4 seconds.
                wait_seconds = 2 ** (attempt + 1)

                print(
                    f"[GEMINI RETRY] Attempt {attempt + 1} failed. "
                    f"Retrying in {wait_seconds} seconds."
                )

                await asyncio.sleep(wait_seconds)

    async def chat(self, user_message: str, mcp_manager) -> str:

        if not user_message or not user_message.strip():
            raise ValueError("Message cannot be empty.")

        # Save the original history length.
        # This allows us to roll back an incomplete turn.
        original_history_length = len(self.history)

        try:

            # 1. Discover tools from connected MCP servers.
            mcp_tools = await mcp_manager.list_all_tools()

            # 2. Convert MCP tools into Gemini function declarations.
            gemini_tool, tool_routes = convert_mcp_tools_to_gemini(
                mcp_tools
            )

            # 3. Add user message to conversation history.
            self.history.append(
                types.Content(
                    role="user",
                    parts=[
                        types.Part.from_text(text=user_message)
                    ],
                )
            )

            # 4. Configure Gemini.
            config = types.GenerateContentConfig(
                tools=[gemini_tool],
                system_instruction=(
                    "You are a helpful personal assistant. "
                    "Use available MCP tools when external "
                    "information is needed. "
                    "Never invent tool results. "
                    "If a tool fails, clearly explain the failure. "
                    "Answer clearly and concisely. "
                    "Never claim that an action was completed "
                    "unless the corresponding tool confirms it."
                ),
            )

            # 5. Run the Gemini tool-calling loop.
            for _ in range(5):

                response = await self._generate_response_with_retry(
                    contents=self.history,
                    config=config,
                )

                # 6. Validate Gemini response.
                if not response.candidates:
                    raise RuntimeError(
                        "Gemini did not return a response."
                    )

                model_content = response.candidates[0].content

                if model_content is None:
                    raise RuntimeError(
                        "Gemini returned an empty response."
                    )

                # 7. Preserve Gemini response in conversation history.
                self.history.append(model_content)

                # 8. Extract function calls.
                function_calls = [
                    part.function_call
                    for part in (model_content.parts or [])
                    if part.function_call is not None
                ]

                # If no tools were requested, return final answer.
                if not function_calls:

                    return (
                        response.text
                        or "I couldn't generate a response."
                    )

                # 9. Execute requested MCP tools.
                function_responses = []

                for function_call in function_calls:

                    tool_name = function_call.name
                    arguments = dict(function_call.args or {})

                    if tool_name not in tool_routes:

                        print(
                            f"[AI AGENT] Unknown tool: {tool_name}"
                        )

                        tool_output = {
                            "error": f"Unknown tool: {tool_name}"
                        }

                    else:

                        server_name = tool_routes[tool_name]

                        print("\n========== MCP TOOL CALL ==========")
                        print(f"Server: {server_name}")
                        print(f"Tool: {tool_name}")
                        print(
                            f"Argument names: {list(arguments.keys())}"
                        )
                        print(f"Arguments: {arguments}")
                        
                        print("===================================")

                        try:

                            # Route the call to the correct MCP server.
                            result = await mcp_manager.call_tool(
                                server_name,
                                tool_name,
                                arguments,
                            )

                            # Check whether MCP returned an error.
                            if result.is_error:

                                print(
                                    f"[MCP ERROR] "
                                    f"{server_name}.{tool_name}"
                                )

                                tool_output = {
                                    "error": "MCP tool execution failed."
                                }

                            else:

                                print(
                                    f"[MCP SUCCESS] "
                                    f"{server_name}.{tool_name}"
                                )

                                # Extract structured result when available.
                                if result.structured_content is not None:

                                    tool_output = (
                                        result.structured_content
                                    )

                                else:

                                    tool_output = [
                                        item.text
                                        for item in result.content
                                        if hasattr(item, "text")
                                    ]

                        except Exception as error:

                            print(
                                f"[MCP CLIENT ERROR] "
                                f"{type(error).__name__}: {error}"
                            )

                            tool_output = {
                                "error": (
                                    "The requested MCP operation failed."
                                )
                            }

                    # 10. Prepare function result for Gemini.
                    print(f"[MCP TOOL OUTPUT] {tool_output}")
                    function_responses.append(
                        types.Part.from_function_response(
                            name=tool_name,
                            response={
                                "result": tool_output
                            },
                        )
                    )

                # 11. Send tool results back to Gemini.
                self.history.append(
                    types.Content(
                        role="user",
                        parts=function_responses,
                    )
                )

            raise RuntimeError(
                "Maximum number of tool-calling rounds reached."
            )

        except Exception:

            # Remove incomplete messages from the failed turn.
            del self.history[original_history_length:]

            raise

    def restore_history(self, messages):
        """
        Restore a conversation from messages stored in PostgreSQL.
        """

        self.history = []

        for message in messages:

            role = (
                "user"
                if message.role == "user"
                else "model"
            )

            content = types.Content(
                role=role,
                parts=[
                    types.Part.from_text(text=message.content)
                ],
            )

            self.history.append(content)

    def reset_history(self):
        """Clear the current conversation history."""
        self.history.clear()
