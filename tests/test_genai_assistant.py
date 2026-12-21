import asyncio

from src.genai import assistant as assistant_module
from src.genai.assistant import HealthOpsAssistant
from datetime import datetime, timedelta, timezone


class FakeIntentExtractor:

    def __init__(self):
        pass

    def extract_intent(self, user_message):
        return {
            "intent": "get_all_doctors",
            "arguments": {},
            "clarification_needed": False,
            "clarification_question": ""
        }


class FakeOrchestrator:

    def __init__(self):
        pass

    async def execute(self, intent, arguments=None):
        return {
            "request_id": "test-request-001",
            "status": "completed",
            "intent": intent,
            "delegated_to": "Doctor Agent",
            "result": {
                "success": True,
                "total_doctors": 5
            }
        }


def setup_fake_components(monkeypatch):

    monkeypatch.setattr(
        assistant_module,
        "IntentExtractor",
        FakeIntentExtractor
    )

    monkeypatch.setattr(
        assistant_module,
        "MultiAgentOrchestrator",
        FakeOrchestrator
    )


def test_successful_read_request(monkeypatch):

    setup_fake_components(monkeypatch)

    assistant = HealthOpsAssistant()

    response = asyncio.run(
        assistant.process_message("Show all doctors")
    )

    assert response["success"] is True
    assert response["status"] == "completed"
    assert response["intent"] == "get_all_doctors"


def test_empty_user_message():

    assistant = HealthOpsAssistant()

    response = asyncio.run(
        assistant.process_message("")
    )

    assert response["success"] is False
    assert response["status"] == "invalid_request"


def test_clarification_required(monkeypatch):

    class ClarificationExtractor:

        def __init__(self):
            pass

        def extract_intent(self, user_message):
            return {
                "intent": "get_patient",
                "arguments": {},
                "clarification_needed": True,
                "clarification_question": "Please provide the patient ID."
            }

    monkeypatch.setattr(
        assistant_module,
        "IntentExtractor",
        ClarificationExtractor
    )

    assistant = HealthOpsAssistant()

    response = asyncio.run(
        assistant.process_message("Show patient details")
    )

    assert response["status"] == "clarification_required"
    assert response["success"] is True


def test_unsupported_request(monkeypatch):

    class UnsupportedExtractor:

        def __init__(self):
            pass

        def extract_intent(self, user_message):
            return {
                "intent": "unsupported",
                "arguments": {},
                "clarification_needed": False,
                "clarification_question": ""
            }

    monkeypatch.setattr(
        assistant_module,
        "IntentExtractor",
        UnsupportedExtractor
    )

    assistant = HealthOpsAssistant()

    response = asyncio.run(
        assistant.process_message("Tell me a joke")
    )

    assert response["success"] is False
    assert response["status"] == "unsupported_request"


def test_booking_requires_confirmation(monkeypatch):

    class BookingExtractor:

        def __init__(self):
            pass

        def extract_intent(self, user_message):
            return {
                "intent": "book_appointment",
                "arguments": {
                    "patient_id": 1,
                    "doctor_id": 1,
                    "appointment_datetime": "2026-12-20 10:00:00"
                },
                "clarification_needed": False,
                "clarification_question": ""
            }

    monkeypatch.setattr(
        assistant_module,
        "IntentExtractor",
        BookingExtractor
    )

    assistant = HealthOpsAssistant()

    response = asyncio.run(
        assistant.process_message(
            "Book an appointment for patient 1 with doctor 1"
        )
    )

    assert response["status"] == "confirmation_required"
    assert response["success"] is True


def test_cancellation_requires_confirmation(monkeypatch):

    class CancellationExtractor:

        def __init__(self):
            pass

        def extract_intent(self, user_message):
            return {
                "intent": "cancel_appointment",
                "arguments": {
                    "appointment_id": 7
                },
                "clarification_needed": False,
                "clarification_question": ""
            }

    monkeypatch.setattr(
        assistant_module,
        "IntentExtractor",
        CancellationExtractor
    )

    assistant = HealthOpsAssistant()

    response = asyncio.run(
        assistant.process_message("Cancel appointment 7")
    )

    assert response["status"] == "confirmation_required"
    assert response["success"] is True

class BookingIntentExtractor:

    def __init__(self):
        pass

    def extract_intent(self, user_message):
        return {
            "intent": "book_appointment",
            "arguments": {
                "patient_id": 1,
                "doctor_id": 1,
                "appointment_datetime": "2026-12-20 10:00:00",
                "duration_minutes": 30
            },
            "clarification_needed": False,
            "clarification_question": ""
        }


class TrackingOrchestrator:

    def __init__(self):
        self.calls = []

    async def execute(self, intent, arguments=None):
        self.calls.append({
            "intent": intent,
            "arguments": arguments
        })

        return {
            "status": "completed",
            "intent": intent,
            "delegated_to": "Appointment Agent",
            "success": True
        }


def test_booking_requires_explicit_confirmation(monkeypatch):

    monkeypatch.setattr(
        assistant_module,
        "IntentExtractor",
        BookingIntentExtractor
    )

    monkeypatch.setattr(
        assistant_module,
        "MultiAgentOrchestrator",
        TrackingOrchestrator
    )

    assistant = HealthOpsAssistant()

    response = asyncio.run(
        assistant.process_message("Book an appointment")
    )

    assert response["status"] == "confirmation_required"
    assert response["confirmation_token"] is not None

    # No database operation before confirmation.
    assert assistant.orchestrator.calls == []


def test_successful_confirmation(monkeypatch):

    monkeypatch.setattr(
        assistant_module,
        "IntentExtractor",
        BookingIntentExtractor
    )

    monkeypatch.setattr(
        assistant_module,
        "MultiAgentOrchestrator",
        TrackingOrchestrator
    )

    assistant = HealthOpsAssistant()

    pending = assistant._create_pending_action(
        "book_appointment",
        {
            "patient_id": 1,
            "doctor_id": 1,
            "appointment_datetime": "2026-12-20 10:00:00"
        }
    )

    token = pending["confirmation_token"]

    response = asyncio.run(
        assistant.confirm_action(token)
    )

    assert response["success"] is True
    assert response["status"] == "completed"
    assert len(assistant.orchestrator.calls) == 1


def test_expired_confirmation_token(monkeypatch):

    monkeypatch.setattr(
        assistant_module,
        "IntentExtractor",
        BookingIntentExtractor
    )

    monkeypatch.setattr(
        assistant_module,
        "MultiAgentOrchestrator",
        TrackingOrchestrator
    )

    assistant = HealthOpsAssistant()

    pending = assistant._create_pending_action(
        "book_appointment",
        {"patient_id": 1, "doctor_id": 1}
    )

    token = pending["confirmation_token"]

    assistant.pending_actions[token]["created_at"] = (
        datetime.now(timezone.utc) - timedelta(minutes=10)
    )

    response = asyncio.run(
        assistant.confirm_action(token)
    )

    assert response["success"] is False
    assert response["status"] == "confirmation_expired"
    assert assistant.orchestrator.calls == []


def test_confirmation_token_cannot_be_reused(monkeypatch):

    monkeypatch.setattr(
        assistant_module,
        "IntentExtractor",
        BookingIntentExtractor
    )

    monkeypatch.setattr(
        assistant_module,
        "MultiAgentOrchestrator",
        TrackingOrchestrator
    )

    assistant = HealthOpsAssistant()

    pending = assistant._create_pending_action(
        "book_appointment",
        {"patient_id": 1, "doctor_id": 1}
    )

    token = pending["confirmation_token"]

    first_response = asyncio.run(
        assistant.confirm_action(token)
    )

    second_response = asyncio.run(
        assistant.confirm_action(token)
    )

    assert first_response["success"] is True
    assert second_response["success"] is False
    assert second_response["status"] == "invalid_confirmation"

    # Only one execution is allowed.
    assert len(assistant.orchestrator.calls) == 1

class MultiTurnBookingExtractor:

    def __init__(self):
        pass

    def extract_intent(self, user_message):
        return {
            "intent": "book_appointment",
            "arguments": {},
            "clarification_needed": True,
            "clarification_question": (
                "Please provide patient ID, doctor ID "
                "and appointment date/time."
            )
        }

    def extract_followup(
        self,
        user_message,
        intent,
        existing_arguments
    ):
        if "Patient ID" in user_message:
            return {"patient_id": 1}

        if "Doctor ID" in user_message:
            return {"doctor_id": 1}

        if "December 20" in user_message:
            return {
                "appointment_datetime": "2026-12-20 10:00:00"
            }

        return {}


def setup_multiturn_components(monkeypatch):

    monkeypatch.setattr(
        assistant_module,
        "IntentExtractor",
        MultiTurnBookingExtractor
    )

    monkeypatch.setattr(
        assistant_module,
        "MultiAgentOrchestrator",
        TrackingOrchestrator
    )


def test_multiturn_booking_collects_all_details(monkeypatch):

    setup_multiturn_components(monkeypatch)

    assistant = HealthOpsAssistant()

    # First message
    response = asyncio.run(
        assistant.process_message("I want to book an appointment.")
    )

    assert response["status"] == "clarification_required"

    # Second message
    response = asyncio.run(
        assistant.process_message("Patient ID is 1.")
    )

    assert response["status"] == "conversation_in_progress"
    assert response["arguments"]["patient_id"] == 1

    # Third message
    response = asyncio.run(
        assistant.process_message("Doctor ID is 1.")
    )

    assert response["status"] == "conversation_in_progress"
    assert response["arguments"]["doctor_id"] == 1

    # Fourth message
    response = asyncio.run(
        assistant.process_message(
            "December 20, 2026 at 10 AM."
        )
    )

    assert response["status"] == "confirmation_required"
    assert response["arguments"]["patient_id"] == 1
    assert response["arguments"]["doctor_id"] == 1
    assert (
        response["arguments"]["appointment_datetime"]
        == "2026-12-20 10:00:00"
    )

    # No operation before confirmation.
    assert assistant.orchestrator.calls == []


def test_multiturn_booking_confirmation(monkeypatch):

    setup_multiturn_components(monkeypatch)

    assistant = HealthOpsAssistant()

    asyncio.run(
        assistant.process_message("I want to book an appointment.")
    )

    asyncio.run(
        assistant.process_message("Patient ID is 1.")
    )

    asyncio.run(
        assistant.process_message("Doctor ID is 1.")
    )

    response = asyncio.run(
        assistant.process_message(
            "December 20, 2026 at 10 AM."
        )
    )

    token = response["confirmation_token"]

    confirmation = asyncio.run(
        assistant.confirm_action(token)
    )

    assert confirmation["success"] is True
    assert confirmation["status"] == "completed"

    # Exactly one execution after confirmation.
    assert len(assistant.orchestrator.calls) == 1


def test_multiturn_conversation_can_be_cancelled(monkeypatch):

    setup_multiturn_components(monkeypatch)

    assistant = HealthOpsAssistant()

    asyncio.run(
        assistant.process_message("I want to book an appointment.")
    )

    response = asyncio.run(
        assistant.process_message("cancel")
    )

    assert response["success"] is True
    assert response["status"] == "conversation_cancelled"

    assert assistant.pending_conversations == {}
    assert assistant.orchestrator.calls == []


def test_multiturn_booking_does_not_execute_before_confirmation(
    monkeypatch
):

    setup_multiturn_components(monkeypatch)

    assistant = HealthOpsAssistant()

    messages = [
        "I want to book an appointment.",
        "Patient ID is 1.",
        "Doctor ID is 1.",
        "December 20, 2026 at 10 AM."
    ]

    for message in messages:
        response = asyncio.run(
            assistant.process_message(message)
        )

    assert response["status"] == "confirmation_required"

    # Booking must not execute automatically.
    assert len(assistant.orchestrator.calls) == 0

class CorrectionBookingExtractor:

    def __init__(self):
        pass

    def extract_intent(self, user_message):
        return {
            "intent": "book_appointment",
            "arguments": {},
            "clarification_needed": True,
            "clarification_question": (
                "Please provide patient ID, doctor ID "
                "and appointment date/time."
            )
        }

    def extract_followup(
        self,
        user_message,
        intent,
        existing_arguments
    ):
        message = user_message.lower()

        # Patient ID extraction and correction
        if "patient id" in message:
            if "2" in message:
                return {"patient_id": 2}
            if "1" in message:
                return {"patient_id": 1}

        # Doctor ID extraction and correction
        if "doctor id" in message:
            if "2" in message:
                return {"doctor_id": 2}
            if "1" in message:
                return {"doctor_id": 1}

        # Appointment date/time extraction and correction
        if "december 21" in message:
            return {
                "appointment_datetime": "2026-12-21 11:00:00"
            }

        if "december 20" in message:
            return {
                "appointment_datetime": "2026-12-20 10:00:00"
            }

        return {}


def setup_correction_components(monkeypatch):

    monkeypatch.setattr(
        assistant_module,
        "IntentExtractor",
        CorrectionBookingExtractor
    )

    monkeypatch.setattr(
        assistant_module,
        "MultiAgentOrchestrator",
        TrackingOrchestrator
    )


def test_patient_id_correction(monkeypatch):

    setup_correction_components(monkeypatch)

    assistant = HealthOpsAssistant()

    # Start booking
    asyncio.run(
        assistant.process_message(
            "I want to book an appointment."
        )
    )

    # Initial patient ID
    response = asyncio.run(
        assistant.process_message(
            "Patient ID is 1."
        )
    )

    assert response["arguments"]["patient_id"] == 1

    # Correct patient ID
    response = asyncio.run(
        assistant.process_message(
            "Actually, patient ID is 2."
        )
    )

    assert response["arguments"]["patient_id"] == 2
    assert response["status"] == "conversation_in_progress"


def test_doctor_id_correction(monkeypatch):

    setup_correction_components(monkeypatch)

    assistant = HealthOpsAssistant()

    asyncio.run(
        assistant.process_message(
            "I want to book an appointment."
        )
    )

    asyncio.run(
        assistant.process_message(
            "Patient ID is 1."
        )
    )

    # Initial doctor ID
    response = asyncio.run(
        assistant.process_message(
            "Doctor ID is 1."
        )
    )

    assert response["arguments"]["doctor_id"] == 1

    # Correct doctor ID
    response = asyncio.run(
        assistant.process_message(
            "Actually, doctor ID is 2."
        )
    )

    assert response["arguments"]["doctor_id"] == 2
    assert response["status"] == "conversation_in_progress"


def test_appointment_datetime_correction(monkeypatch):

    setup_correction_components(monkeypatch)

    assistant = HealthOpsAssistant()

    asyncio.run(
        assistant.process_message(
            "I want to book an appointment."
        )
    )

    asyncio.run(
        assistant.process_message(
            "Patient ID is 1."
        )
    )

    # Initial appointment date/time
    response = asyncio.run(
        assistant.process_message(
            "December 20, 2026 at 10 AM."
        )
    )

    assert (
        response["arguments"]["appointment_datetime"]
        == "2026-12-20 10:00:00"
    )

    # Correct appointment date/time
    response = asyncio.run(
        assistant.process_message(
            "Actually, December 21, 2026 at 11 AM."
        )
    )

    assert (
        response["arguments"]["appointment_datetime"]
        == "2026-12-21 11:00:00"
    )

    assert response["status"] == "conversation_in_progress"