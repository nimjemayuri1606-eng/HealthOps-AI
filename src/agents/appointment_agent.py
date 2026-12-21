from src.mcp_client.tool_client import MCPToolClient


class AppointmentAgent:
    """
    Appointment Agent responsible for managing healthcare appointments
    through HealthOps AI MCP tools.
    """

    def __init__(self):
        self.mcp_client = MCPToolClient()
        self.agent_name = "Appointment Agent"

    async def book_appointment(
        self,
        patient_id: int,
        doctor_id: int,
        appointment_datetime: str,
        duration_minutes: int = 30,
        appointment_type: str | None = None
    ) -> dict:
        """Book an appointment for a patient with a doctor."""

        if patient_id <= 0 or doctor_id <= 0:
            return {
                "success": False,
                "message": "Patient ID and Doctor ID must be greater than zero."
            }

        if duration_minutes <= 0:
            return {
                "success": False,
                "message": "Appointment duration must be greater than zero."
            }

        if not appointment_datetime or not appointment_datetime.strip():
            return {
                "success": False,
                "message": "Appointment date and time are required."
            }

        return await self.mcp_client.call_tool(
            "book_appointment",
            arguments={
                "patient_id": patient_id,
                "doctor_id": doctor_id,
                "appointment_datetime": appointment_datetime,
                "duration_minutes": duration_minutes,
                "appointment_type": appointment_type
            }
        )

    async def get_appointment(self, appointment_id: int) -> dict:
        """Retrieve appointment details using appointment ID."""

        if appointment_id <= 0:
            return {
                "success": False,
                "message": "Appointment ID must be greater than zero."
            }

        return await self.mcp_client.call_tool(
            "get_appointment",
            arguments={
                "appointment_id": appointment_id
            }
        )

    async def get_patient_appointments(self, patient_id: int) -> dict:
        """Retrieve all appointments associated with a patient."""

        if patient_id <= 0:
            return {
                "success": False,
                "message": "Patient ID must be greater than zero."
            }

        return await self.mcp_client.call_tool(
            "get_patient_appointments",
            arguments={
                "patient_id": patient_id
            }
        )

    async def get_all_appointments(self) -> dict:
        """Retrieve all appointments through MCP."""

        return await self.mcp_client.call_tool(
            "get_all_appointments",
            arguments={}
        )

    async def reschedule_appointment(
        self,
        appointment_id: int,
        new_appointment_datetime: str
    ) -> dict:
        """Reschedule an existing appointment."""

        if appointment_id <= 0:
            return {
                "success": False,
                "message": "Appointment ID must be greater than zero."
            }

        if (
            not new_appointment_datetime
            or not new_appointment_datetime.strip()
        ):
            return {
                "success": False,
                "message": "New appointment date and time are required."
            }

        return await self.mcp_client.call_tool(
            "reschedule_appointment",
            arguments={
                "appointment_id": appointment_id,
                "new_appointment_datetime": new_appointment_datetime
            }
        )

    async def cancel_appointment(self, appointment_id: int) -> dict:
        """Cancel a scheduled appointment."""

        if appointment_id <= 0:
            return {
                "success": False,
                "message": "Appointment ID must be greater than zero."
            }

        return await self.mcp_client.call_tool(
            "cancel_appointment",
            arguments={
                "appointment_id": appointment_id
            }
        )