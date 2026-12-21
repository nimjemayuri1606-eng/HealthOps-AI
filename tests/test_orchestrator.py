import asyncio

from src.orchestration import orchestrator as orchestrator_module
from src.orchestration.orchestrator import MultiAgentOrchestrator


class FakeSupervisorAgent:

    def __init__(self):
        pass

    async def route_request(self, intent, arguments=None):
        return {
            "success": True,
            "supervisor": "Supervisor Agent",
            "delegated_to": "Patient Agent",
            "intent": intent,
            "result": {
                "patient_id": 1
            }
        }

    def get_available_agents(self):
        return {
            "total_agents": 4,
            "agents": [
                "Patient Agent",
                "Doctor Agent",
                "Appointment Agent",
                "Audit Agent"
            ],
            "supported_intents": [
                "get_patient",
                "get_doctor"
            ]
        }


def test_orchestrator_system_status(monkeypatch):

    monkeypatch.setattr(
        orchestrator_module,
        "SupervisorAgent",
        FakeSupervisorAgent
    )

    orchestrator = MultiAgentOrchestrator()

    status = orchestrator.get_system_status()

    assert status["status"] == "ready"
    assert status["total_agents"] == 4
    assert "Patient Agent" in status["agents"]


def test_orchestrator_execute_success(monkeypatch):

    monkeypatch.setattr(
        orchestrator_module,
        "SupervisorAgent",
        FakeSupervisorAgent
    )

    orchestrator = MultiAgentOrchestrator()

    response = asyncio.run(
        orchestrator.execute(
            intent="get_patient",
            arguments={"patient_id": 1}
        )
    )

    assert response["status"] == "completed"
    assert response["intent"] == "get_patient"
    assert response["delegated_to"] == "Patient Agent"
    assert response["result"]["success"] is True
    assert response["request_id"] is not None


def test_orchestrator_execute_failed_request(monkeypatch):

    class FailedSupervisorAgent:

        async def route_request(self, intent, arguments=None):
            return {
                "success": False,
                "message": "Unsupported intent"
            }

        def get_available_agents(self):
            return {
                "total_agents": 0,
                "agents": [],
                "supported_intents": []
            }

    monkeypatch.setattr(
        orchestrator_module,
        "SupervisorAgent",
        FailedSupervisorAgent
    )

    orchestrator = MultiAgentOrchestrator()

    response = asyncio.run(
        orchestrator.execute("unknown_intent")
    )

    assert response["status"] == "failed"
    assert response["intent"] == "unknown_intent"


def test_orchestrator_handles_exception(monkeypatch):

    class ExceptionSupervisorAgent:

        async def route_request(self, intent, arguments=None):
            raise RuntimeError("Test execution error")

        def get_available_agents(self):
            return {
                "total_agents": 0,
                "agents": [],
                "supported_intents": []
            }

    monkeypatch.setattr(
        orchestrator_module,
        "SupervisorAgent",
        ExceptionSupervisorAgent
    )

    orchestrator = MultiAgentOrchestrator()

    response = asyncio.run(
        orchestrator.execute("get_patient")
    )

    assert response["status"] == "failed"
    assert response["message"] == (
        "Unable to execute the requested operation."
    )

def test_orchestrator_health_check_success(monkeypatch):

    class HealthCheckSupervisorAgent:

        async def route_request(self, intent, arguments=None):
            return {
                "success": True,
                "supervisor": "Supervisor Agent",
                "delegated_to": "Health Agent",
                "intent": intent,
                "result": {
                    "success": True,
                    "result": (
                        "HealthOps AI MCP Server is running successfully!"
                    )
                }
            }

        def get_available_agents(self):
            return {
                "total_agents": 5,
                "agents": [
                    "Patient Agent",
                    "Doctor Agent",
                    "Appointment Agent",
                    "Audit Agent",
                    "Health Agent"
                ],
                "supported_intents": [
                    "health_check"
                ]
            }

    monkeypatch.setattr(
        orchestrator_module,
        "SupervisorAgent",
        HealthCheckSupervisorAgent
    )

    orchestrator = MultiAgentOrchestrator()

    response = asyncio.run(
        orchestrator.execute(
            intent="health_check",
            arguments={}
        )
    )

    assert response["status"] == "completed"
    assert response["intent"] == "health_check"
    assert response["delegated_to"] == "Health Agent"
    assert response["result"]["success"] is True
    assert (
        response["result"]["result"]["result"]
        == "HealthOps AI MCP Server is running successfully!"
    )