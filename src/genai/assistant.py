from datetime import datetime, timedelta, timezone
from uuid import uuid4

from src.genai.intent_extractor import (
    IntentExtractor,
    REQUIRED_ARGUMENTS
)
from src.orchestration.orchestrator import MultiAgentOrchestrator


class HealthOpsAssistant:
    """
    Natural-language healthcare operations assistant.
    """

    READ_ONLY_INTENTS = {
        "get_patient",
        "get_all_patients",
        "get_doctor",
        "get_all_doctors",
        "get_doctors_by_specialization",
        "get_appointment",
        "get_all_appointments",
        "get_patient_appointments",
        "get_audit_log",
        "get_all_audit_logs",
        "get_entity_audit_logs",
        "health_check"
    }

    WRITE_INTENTS = {
        "book_appointment",
        "cancel_appointment",
        "reschedule_appointment"
    }

    CONFIRMATION_EXPIRY_MINUTES = 10
    CONVERSATION_EXPIRY_MINUTES = 10

    def __init__(self):
        self.intent_extractor = IntentExtractor()
        self.orchestrator = MultiAgentOrchestrator()

        self.pending_actions = {}
        self.pending_conversations = {}

    async def process_message(self, user_message: str) -> dict:
        """Process a user message."""

        if (
            not isinstance(user_message, str)
            or not user_message.strip()
        ):
            return {
                "success": False,
                "status": "invalid_request",
                "message": "Please enter a valid request."
            }

        try:
            # Continue active conversation.
            if "default" in self.pending_conversations:
                return self._process_followup(user_message)
            
            print("\n========== PROCESS_MESSAGE CALLED ==========")
            print("User Message:", repr(user_message))
            print("===========================================\n")

            extracted = self.intent_extractor.extract_intent(
                user_message
            )

            extracted = self.intent_extractor.extract_intent(
                user_message
            )

            intent = extracted["intent"]
            arguments = extracted["arguments"]

            if intent == "unsupported":
                return {
                    "success": False,
                    "status": "unsupported_request",
                    "message": (
                        "Please ask about patients, doctors, "
                        "appointments or audit records."
                    )
                }

            # Missing information.
            if extracted["clarification_needed"]:

                if intent in self.WRITE_INTENTS:
                    self.pending_conversations["default"] = {
                        "intent": intent,
                        "arguments": arguments,
                        "last_activity_at": datetime.now(
                            timezone.utc
                        )
                    }

                return {
                    "success": True,
                    "status": "clarification_required",
                    "message": extracted[
                        "clarification_question"
                    ],
                    "intent": intent,
                    "arguments": arguments
                }

            # Write operation: confirmation required.
            if intent in self.WRITE_INTENTS:
                return self._create_pending_action(
                    intent,
                    arguments
                )

            # Read-only operation.
            if intent not in self.READ_ONLY_INTENTS:
                return {
                    "success": False,
                    "status": "unsupported_request",
                    "message": (
                        "This operation is not available."
                    )
                }

            execution_result = await self.orchestrator.execute(
                intent=intent,
                arguments=arguments
            )

            completed = (
                execution_result["status"] == "completed"
            )

            agent_result = (
                execution_result
                .get("result", {})
                .get("result", {})
            )

            if completed:
                message = "Request processed successfully."
            else:
                message = agent_result.get(
                    "message",
                    "Unable to process the request."
                )

            return {
                "success": completed,
                "status": execution_result["status"],
                "message": message,
                "intent": intent,
                "execution": execution_result
            }

        except (ValueError, RuntimeError) as error:
            return {
                "success": False,
                "status": "processing_error",
                "message": str(error)
            }

    def _process_followup(self, user_message: str) -> dict:
        """Process missing information or corrections."""

        conversation = self.pending_conversations.get(
            "default"
        )

        if conversation is None:
            return {
                "success": False,
                "status": "no_active_conversation",
                "message": "No active conversation found."
            }

        # Check inactivity timeout.
        last_activity_at = conversation[
            "last_activity_at"
        ]

        expiry_time = last_activity_at + timedelta(
            minutes=self.CONVERSATION_EXPIRY_MINUTES
        )

        if datetime.now(timezone.utc) > expiry_time:
            self.pending_conversations.pop(
                "default",
                None
            )

            return {
                "success": False,
                "status": "conversation_expired",
                "message": (
                    "Your appointment request has expired "
                    "due to inactivity. Please start a "
                    "new request."
                )
            }

        # Cancel an incomplete conversation.
        if user_message.strip().lower() in {
            "cancel",
            "stop",
            "never mind",
            "nevermind"
        }:
            self.pending_conversations.pop(
                "default",
                None
            )

            return {
                "success": True,
                "status": "conversation_cancelled",
                "message": (
                    "The appointment request was cancelled. "
                    "No changes were made."
                )
            }

        # Refresh the inactivity timer.
        conversation["last_activity_at"] = datetime.now(
            timezone.utc
        )

        intent = conversation["intent"]
        existing_arguments = conversation["arguments"]

        # Extract newly supplied values, including corrections.
        new_arguments = self.intent_extractor.extract_followup(
            user_message=user_message,
            intent=intent,
            existing_arguments=existing_arguments
        )

        allowed_fields = set(
            REQUIRED_ARGUMENTS[intent]
        )

        if intent == "book_appointment":
            allowed_fields.update({
                "duration_minutes",
                "appointment_type"
            })

        # Merge new values.
        # If the field already exists, replace it.
        for field, value in new_arguments.items():
            if (
                field in allowed_fields
                and value is not None
                and value != ""
            ):
                existing_arguments[field] = value

        # Find missing required fields.
        missing_fields = [
            field
            for field in REQUIRED_ARGUMENTS[intent]
            if field not in existing_arguments
            or existing_arguments[field] is None
            or existing_arguments[field] == ""
        ]

        if missing_fields:
            return {
                "success": True,
                "status": "conversation_in_progress",
                "message": (
                    "Please provide: "
                    + ", ".join(missing_fields)
                ),
                "intent": intent,
                "arguments": existing_arguments
            }

        # All required information collected.
        self.pending_conversations.pop(
            "default",
            None
        )

        # Still require explicit confirmation.
        return self._create_pending_action(
            intent,
            existing_arguments
        )

    def _create_pending_action(
        self,
        intent: str,
        arguments: dict
    ) -> dict:
        """Create a pending confirmation action."""

        confirmation_token = str(uuid4())

        self.pending_actions[confirmation_token] = {
            "intent": intent,
            "arguments": arguments,
            "created_at": datetime.now(timezone.utc)
        }

        return {
            "success": True,
            "status": "confirmation_required",
            "message": (
                "This operation will modify appointment "
                "records. Please review the details and "
                "explicitly confirm before execution."
            ),
            "confirmation_token": confirmation_token,
            "intent": intent,
            "arguments": arguments,
            "expires_in_minutes": (
                self.CONFIRMATION_EXPIRY_MINUTES
            )
        }

    async def confirm_action(
        self,
        confirmation_token: str
    ) -> dict:
        """Execute a write operation after confirmation."""

        print("\n========== CONFIRM ACTION CALLED ==========")
        print("Confirmation Token:", confirmation_token)
        print("==========================================\n")

        if not isinstance(confirmation_token, str):
            return {
                "success": False,
                "status": "invalid_confirmation",
                "message": "Invalid confirmation token."
            }

        # Remove token so it cannot be reused.
        pending = self.pending_actions.pop(
            confirmation_token,
            None
        )

        if pending is None:
            return {
                "success": False,
                "status": "invalid_confirmation",
                "message": (
                    "Confirmation token is invalid, expired "
                    "or already used."
                )
            }

        created_at = pending["created_at"]

        expiry_time = created_at + timedelta(
            minutes=self.CONFIRMATION_EXPIRY_MINUTES
        )

        if datetime.now(timezone.utc) > expiry_time:
            return {
                "success": False,
                "status": "confirmation_expired",
                "message": (
                    "Confirmation expired. Please submit "
                    "the request again."
                )
            }

        print("\n========== EXECUTING PENDING ACTION ==========")
        print("Intent:", pending["intent"])
        print("Arguments:", pending["arguments"])
        print("=============================================\n")

        # Execute the confirmed operation only once.
        execution_result = await self.orchestrator.execute(
            intent=pending["intent"],
            arguments=pending["arguments"]
        )

        completed = (
            execution_result["status"] == "completed"
        )

        return {
            "success": completed,
            "status": execution_result["status"],
            "message": (
                "Confirmed operation executed successfully."
                if completed
                else "Unable to execute the confirmed operation."
            ),
            "intent": pending["intent"],
            "execution": execution_result
        }

    def get_system_status(self) -> dict:
        """Return assistant system status."""

        return {
            "assistant": "HealthOps AI",
            "llm": "Qwen 2.5 3B",
            "runtime": "Ollama",
            "status": "ready",
            "pending_confirmations": len(
                self.pending_actions
            ),
            "pending_conversations": len(
                self.pending_conversations
            )
        }