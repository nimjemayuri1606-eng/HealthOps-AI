import logging

logger = logging.getLogger(__name__)

from src.agents.patient_agent import PatientAgent
from src.agents.doctor_agent import DoctorAgent
from src.agents.appointment_agent import AppointmentAgent
from src.agents.audit_agent import AuditAgent
from src.agents.health_agent import HealthAgent


class SupervisorAgent:
    """
    Supervisor Agent coordinates specialized healthcare agents
    and delegates requests to the appropriate agent.
    """

    def __init__(self):
        self.patient_agent = PatientAgent()
        self.doctor_agent = DoctorAgent()
        self.appointment_agent = AppointmentAgent()
        self.audit_agent = AuditAgent()
        self.health_agent = HealthAgent()

        self.agent_name = "Supervisor Agent"

        self.supported_intents = {
            "get_patient",
            "get_all_patients",
            "get_doctor",
            "get_all_doctors",
            "get_doctors_by_specialization",
            "book_appointment",
            "get_appointment",
            "get_all_appointments",
            "get_patient_appointments",
            "cancel_appointment",
            "reschedule_appointment",
            "get_audit_log",
            "get_all_audit_logs",
            "get_entity_audit_logs",
            "health_check"
        }

    async def route_request(
        self,
        intent: str,
        arguments: dict | None = None
    ) -> dict:
        """
        Route a structured request to the appropriate specialized agent.

        Args:
            intent: Requested operation.
            arguments: Arguments required by the operation.
        """

        arguments = arguments or {}

        if intent not in self.supported_intents:
            return {
                "success": False,
                "message": f"Unsupported intent: {intent}",
                "supported_intents": sorted(self.supported_intents)
            }

        try:

            # Patient Agent
            if intent == "get_patient":
                result = await self.patient_agent.get_patient(
                    arguments.get("patient_id", 0)
                )

                agent = "Patient Agent"

            elif intent == "get_all_patients":
                result = await self.patient_agent.get_all_patients()

                agent = "Patient Agent"

            # Doctor Agent
            elif intent == "get_doctor":
                result = await self.doctor_agent.get_doctor(
                    arguments.get("doctor_id", 0)
                )

                agent = "Doctor Agent"

            elif intent == "get_all_doctors":
                result = await self.doctor_agent.get_all_doctors()

                agent = "Doctor Agent"

            elif intent == "get_doctors_by_specialization":
                result = await self.doctor_agent.get_doctors_by_specialization(
                    arguments.get("specialization", "")
                )

                agent = "Doctor Agent"

            # Appointment Agent
            elif intent == "book_appointment":
                result = await self.appointment_agent.book_appointment(
                    patient_id=arguments.get("patient_id", 0),
                    doctor_id=arguments.get("doctor_id", 0),
                    appointment_datetime=arguments.get(
                        "appointment_datetime", ""
                    ),
                    duration_minutes=arguments.get(
                        "duration_minutes", 30
                    ),
                    appointment_type=arguments.get("appointment_type")
                )

                agent = "Appointment Agent"

            elif intent == "get_appointment":
                result = await self.appointment_agent.get_appointment(
                    arguments.get("appointment_id", 0)
                )

                agent = "Appointment Agent"
            
            elif intent == "get_all_appointments":
                result = await self.appointment_agent.get_all_appointments()
                agent = "Appointment Agent"

            elif intent == "get_patient_appointments":
                result = await self.appointment_agent.get_patient_appointments(
                    arguments.get("patient_id", 0)
                )

                agent = "Appointment Agent"

            elif intent == "cancel_appointment":
                result = await self.appointment_agent.cancel_appointment(
                    arguments.get("appointment_id", 0)
                )

                agent = "Appointment Agent"
            elif intent == "reschedule_appointment":
                result = await self.appointment_agent.reschedule_appointment(
                    appointment_id=arguments.get("appointment_id", 0),
                    new_appointment_datetime=arguments.get(
                        "new_appointment_datetime", ""
                    )
                )

                agent = "Appointment Agent"

            # Audit Agent
            elif intent == "get_audit_log":
                result = await self.audit_agent.get_audit_log(
                    arguments.get("log_id", 0)
                )

                agent = "Audit Agent"

            elif intent == "get_all_audit_logs":
                result = await self.audit_agent.get_all_audit_logs()

                agent = "Audit Agent"

            elif intent == "get_entity_audit_logs":
                result = await self.audit_agent.get_entity_audit_logs(
                    entity_type=arguments.get("entity_type", ""),
                    entity_id=arguments.get("entity_id", 0)
                )

                agent = "Audit Agent"

            # Health Agent
            elif intent == "health_check":
                result = await self.health_agent.health_check()

                agent = "Health Agent"


            return {
                "success": result.get("success", False),
                "supervisor": self.agent_name,
                "delegated_to": agent,
                "intent": intent,
                "result": result
            }

        except Exception:
            logger.exception(
                "Supervisor routing failed for intent: %s",
                intent
            )

            return {
                "success": False,
                "supervisor": self.agent_name,
                "intent": intent,
                "message": "An error occurred while processing the request."
            }

    def get_available_agents(self) -> dict:
        """Return information about registered specialized agents."""

        return {
            "supervisor": self.agent_name,
            "agents": [
                "Patient Agent",
                "Doctor Agent",
                "Appointment Agent",
                "Audit Agent",
                "Health Agent"
            ],
            "total_agents": 5,
            "supported_intents": sorted(self.supported_intents)
        }