from src.mcp_client.tool_client import MCPToolClient


class DoctorAgent:
    """
    Doctor Agent responsible for doctor-related operations
    through HealthOps AI MCP tools.
    """

    def __init__(self):
        self.mcp_client = MCPToolClient()
        self.agent_name = "Doctor Agent"

    async def get_doctor(self, doctor_id: int) -> dict:
        """Retrieve doctor information using doctor ID."""

        if doctor_id <= 0:
            return {
                "success": False,
                "message": "Doctor ID must be greater than zero."
            }

        return await self.mcp_client.call_tool(
            "get_doctor",
            arguments={
                "doctor_id": doctor_id
            }
        )

    async def get_all_doctors(self) -> dict:
        """Retrieve all registered doctors."""

        return await self.mcp_client.call_tool(
            "get_all_doctors",
            arguments={}
        )

    async def get_doctors_by_specialization(
        self,
        specialization: str
    ) -> dict:
        """Find available doctors by medical specialization."""

        if not specialization or not specialization.strip():
            return {
                "success": False,
                "message": "Specialization cannot be empty."
            }

        return await self.mcp_client.call_tool(
            "get_doctors_by_specialization",
            arguments={
                "specialization": specialization.strip()
            }
        )