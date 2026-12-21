from src.mcp_client.tool_client import MCPToolClient


class PatientAgent:
    """
    Patient Agent responsible for handling patient-related requests
    through HealthOps AI MCP tools.
    """

    def __init__(self):
        self.mcp_client = MCPToolClient()
        self.agent_name = "Patient Agent"

    async def get_patient(self, patient_id: int) -> dict:
        """
        Retrieve patient information using patient ID.
        """

        if patient_id <= 0:
            return {
                "success": False,
                "message": "Patient ID must be greater than zero."
            }

        result = await self.mcp_client.call_tool(
            "get_patient",
            arguments={
                "patient_id": patient_id
            }
        )

        return result

    async def get_all_patients(self) -> dict:
        """
        Retrieve all registered patients.
        """

        result = await self.mcp_client.call_tool(
            "get_all_patients",
            arguments={}
        )

        return result