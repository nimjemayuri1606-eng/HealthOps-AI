import logging
from datetime import datetime, timezone
from uuid import uuid4

from src.agents.supervisor_agent import SupervisorAgent

logger = logging.getLogger(__name__)


class MultiAgentOrchestrator:
    """
    Central orchestration layer for HealthOps AI.

    Receives requests, delegates them to the Supervisor Agent,
    and returns standardized execution responses.
    """

    def __init__(self):
        self.supervisor = SupervisorAgent()
        self.orchestrator_name = "HealthOps AI Multi-Agent Orchestrator"

    async def execute(
        self,
        intent: str,
        arguments: dict | None = None
    ) -> dict:
        """
        Execute a request through the Supervisor Agent.

        Args:
            intent: Requested operation.
            arguments: Parameters required by the operation.
        """

        request_id = str(uuid4())
        started_at = datetime.now(timezone.utc)

        logger.info(
            "Request started: request_id=%s intent=%s",
            request_id,
            intent
        )

        try:
            result = await self.supervisor.route_request(
                intent=intent,
                arguments=arguments or {}
            )

            completed_at = datetime.now(timezone.utc)

            response = {
                "request_id": request_id,
                "orchestrator": self.orchestrator_name,
                "status": "completed" if result.get("success") else "failed",
                "intent": intent,
                "started_at": started_at.isoformat(),
                "completed_at": completed_at.isoformat(),
                "delegated_to": result.get("delegated_to"),
                "result": result
            }

            logger.info(
                "Request completed: request_id=%s status=%s",
                request_id,
                response["status"]
            )

            return response

        except Exception:
            logger.exception(
                "Request execution failed: request_id=%s",
                request_id
            )

            return {
                "request_id": request_id,
                "orchestrator": self.orchestrator_name,
                "status": "failed",
                "intent": intent,
                "message": "Unable to execute the requested operation."
            }

    def get_system_status(self) -> dict:
        """Return the registered multi-agent system information."""

        agents = self.supervisor.get_available_agents()

        return {
            "system": self.orchestrator_name,
            "status": "ready",
            "total_agents": agents["total_agents"],
            "agents": agents["agents"],
            "supported_intents": agents["supported_intents"]
        }