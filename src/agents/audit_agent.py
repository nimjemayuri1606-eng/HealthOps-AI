from src.mcp_client.tool_client import MCPToolClient


class AuditAgent:
    """
    Audit Agent responsible for monitoring and retrieving
    healthcare operation audit records through MCP tools.
    """

    def __init__(self):
        self.mcp_client = MCPToolClient()
        self.agent_name = "Audit Agent"

    async def get_audit_log(self, log_id: int) -> dict:
        """Retrieve an audit log using its ID."""

        if log_id <= 0:
            return {
                "success": False,
                "message": "Log ID must be greater than zero."
            }

        return await self.mcp_client.call_tool(
            "get_audit_log",
            arguments={
                "log_id": log_id
            }
        )

    async def get_all_audit_logs(self) -> dict:
        """Retrieve all audit logs."""

        return await self.mcp_client.call_tool(
            "get_all_audit_logs",
            arguments={}
        )

    async def get_entity_audit_logs(
        self,
        entity_type: str,
        entity_id: int
    ) -> dict:
        """Retrieve audit history for a specific entity."""

        if not entity_type or not entity_type.strip():
            return {
                "success": False,
                "message": "Entity type cannot be empty."
            }

        if entity_id <= 0:
            return {
                "success": False,
                "message": "Entity ID must be greater than zero."
            }

        return await self.mcp_client.call_tool(
            "get_entity_audit_logs",
            arguments={
                "entity_type": entity_type.strip(),
                "entity_id": entity_id
            }
        )