from src.mcp_client.tool_client import MCPToolClient


class HealthAgent:
    """
    Health Agent responsible for checking HealthOps AI system health
    through the MCP server.
    """

    def __init__(self):
        self.mcp_client = MCPToolClient()
        self.agent_name = "Health Agent"

    async def health_check(self) -> dict:
        """
        Check whether the HealthOps AI MCP server is running.
        """

        result = await self.mcp_client.call_tool(
            "health_check",
            arguments={}
        )

        return result