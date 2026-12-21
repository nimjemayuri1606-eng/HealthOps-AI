import json
import sys

from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters


class MCPToolClient:
    """Reusable client for communicating with HealthOps AI MCP tools."""

    def __init__(self):
        self.server_params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "src.mcp_server.server"]
        )

    async def call_tool(self, tool_name: str, arguments: dict | None = None):
        """Connect to MCP server and execute a requested tool."""

        try:
            async with stdio_client(self.server_params) as (
                read_stream,
                write_stream
            ):

                async with ClientSession(
                    read_stream,
                    write_stream
                ) as session:

                    await session.initialize()

                    result = await session.call_tool(
                        tool_name,
                        arguments=arguments or {}
                    )

                    response_text = "\n".join(
                        content.text
                        for content in result.content
                        if hasattr(content, "text")
                    )

                    if result.is_error:
                        return {
                            "success": False,
                            "message": response_text or "MCP tool execution failed."
                        }

                    try:
                        return json.loads(response_text)

                    except json.JSONDecodeError:
                        return {
                            "success": True,
                            "result": response_text
                        }

        except Exception:
            raise