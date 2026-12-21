import re

from src.genai.llm_client import QwenLLMClient


SUPPORTED_INTENTS = [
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
]


REQUIRED_ARGUMENTS = {
    "get_patient": ["patient_id"],
    "get_all_patients": [],
    "get_doctor": ["doctor_id"],
    "get_all_doctors": [],
    "get_doctors_by_specialization": ["specialization"],
    "book_appointment": [
        "patient_id",
        "doctor_id",
        "appointment_datetime"
    ],
    "get_appointment": ["appointment_id"],
    "get_all_appointments": [],
    "get_patient_appointments": ["patient_id"],
    "cancel_appointment": ["appointment_id"],
    "reschedule_appointment": [
        "appointment_id",
        "new_appointment_datetime"
    ],
    "get_audit_log": ["log_id"],
    "get_all_audit_logs": [],
    "get_entity_audit_logs": ["entity_type", "entity_id"],
    "health_check": []
}


ID_ARGUMENTS = [
    "patient_id",
    "doctor_id",
    "appointment_id",
    "log_id",
    "entity_id"
]


INTENT_SCHEMA = {
    "type": "object",
    "properties": {
        "intent": {
            "type": "string",
            "enum": SUPPORTED_INTENTS + ["unsupported"]
        },
        "arguments": {
            "type": "object",
            "additionalProperties": True
        },
        "clarification_needed": {
            "type": "boolean"
        },
        "clarification_question": {
            "type": "string"
        }
    },
    "required": [
        "intent",
        "arguments",
        "clarification_needed",
        "clarification_question"
    ]
}


FOLLOWUP_SCHEMA = {
    "type": "object",
    "properties": {
        "arguments": {
            "type": "object",
            "additionalProperties": True
        }
    },
    "required": ["arguments"]
}


class IntentExtractor:
    """
    Extracts user intents and arguments using Qwen 2.5 3B.
    Supports extracting corrected values during follow-up conversations.
    """

    def __init__(self):
        self.llm = QwenLLMClient()


    def _normalize_arguments(self, arguments: dict) -> dict:
        """Convert extracted argument values into expected types."""

        normalized = arguments.copy()

        for field in ID_ARGUMENTS:
            if field in normalized:
                raw_value = normalized[field]

                try:
                    # Handle values such as "patient 1", "doctor 2"
                    if isinstance(raw_value, str):
                        match = re.search(r"\d+", raw_value)

                        if not match:
                            raise ValueError

                        value = int(match.group())

                    else:
                        value = int(raw_value)

                except (TypeError, ValueError):
                    raise ValueError(
                        f"{field} must be a valid integer."
                    )

                if value <= 0:
                    raise ValueError(
                        f"{field} must be greater than zero."
                    )

                normalized[field] = value

        if "duration_minutes" in normalized:
            try:
                duration = int(normalized["duration_minutes"])
            except (TypeError, ValueError):
                raise ValueError(
                    "duration_minutes must be an integer."
                )

            if duration <= 0:
                raise ValueError(
                    "duration_minutes must be greater than zero."
                )

            normalized["duration_minutes"] = duration

        return normalized

    def extract_intent(self, user_message: str) -> dict:
        """Extract the initial intent and its arguments."""

        if (
            not isinstance(user_message, str)
            or not user_message.strip()
        ):
            raise ValueError("User message cannot be empty.")
        
                # Deterministic health-check intent detection
        normalized_message = user_message.strip().lower()

        health_check_phrases = {
            "check system health",
            "check health",
            "health check",
            "check server health",
            "is the server running",
            "is system running",
            "check system status",
            "check server status"
        }

        if normalized_message in health_check_phrases:
            return {
                "intent": "health_check",
                "arguments": {},
                "clarification_needed": False,
                "clarification_question": ""
            }

        prompt = f"""
You are the intent extraction component of HealthOps AI.

Identify the user's intent and extract explicitly provided arguments.

SUPPORTED INTENTS:

{REQUIRED_ARGUMENTS}

RULES:

- Return only exact supported intent names.
- Never invent patient, doctor or appointment IDs.
- Extract only information explicitly provided.
- Do not guess missing arguments.
- If required arguments are missing, request clarification.
- For unsupported requests, use "unsupported".
- Do not provide medical diagnosis or treatment advice.
- Do not execute database operations.
- Booking and cancellation require separate confirmation.

- Rescheduling an appointment also requires separate confirmation.

RESCHEDULING INTENT RULES:

1. If the user asks to change, move, or reschedule an existing
   appointment, select "reschedule_appointment".

2. Extract the existing appointment ID as an integer.

3. Extract the requested new date and time into
   "new_appointment_datetime".

4. Do not confuse rescheduling with booking a new appointment.

5. If the appointment ID or new date/time is missing,
   request clarification.

EXAMPLES:

User: Reschedule appointment 11 to 2026-12-23 at 11:00 AM.

Output:
{{
    "intent": "reschedule_appointment",
    "arguments": {{
        "appointment_id": 11,
        "new_appointment_datetime": "2026-12-23 11:00:00"
    }},
    "clarification_needed": false,
    "clarification_question": ""
}}

APPOINTMENT INTENT RULES:

1. If the user asks to show, list, or retrieve ALL appointments,
   select the intent "get_all_appointments".
   This intent does not require any arguments.

2. If the user asks for appointments belonging to a specific patient,
   select the intent "get_patient_appointments".
   Extract the patient_id as an integer.

Examples:
User: Show all appointments
Output: {{"intent": "get_all_appointments", "arguments": {{}}}}

User: Show appointments for patient 1
Output: {{"intent": "get_patient_appointments", "arguments": {{"patient_id": 1}}}}

EXAMPLES:

User: Find available cardiologists.
Output:
{{
  "intent": "get_doctors_by_specialization",
  "arguments": {{"specialization": "Cardiology"}},
  "clarification_needed": false,
  "clarification_question": ""
}}

User: Show patient details.
Output:
{{
  "intent": "get_patient",
  "arguments": {{}},
  "clarification_needed": true,
  "clarification_question": "Please provide the patient ID."
}}

User: {user_message}
"""

        result = self.llm.generate_json(
            prompt=prompt,
            schema=INTENT_SCHEMA
        )

        print("\n========== QWEN INTENT OUTPUT ==========")
        print(result)
        print("=======================================\n")

        intent = result.get("intent")
        arguments = result.get("arguments", {})

        if (
            intent not in SUPPORTED_INTENTS
            and intent != "unsupported"
        ):
            raise ValueError("Qwen returned an unsupported intent.")

        if not isinstance(arguments, dict):
            raise ValueError("Invalid arguments returned by Qwen.")

        arguments = self._normalize_arguments(arguments)

        if intent in SUPPORTED_INTENTS:
            missing = [
                field
                for field in REQUIRED_ARGUMENTS[intent]
                if field not in arguments
                or arguments[field] is None
                or arguments[field] == ""
            ]

            if missing:
                return {
                    "intent": intent,
                    "arguments": arguments,
                    "clarification_needed": True,
                    "clarification_question": (
                        "Please provide: " + ", ".join(missing)
                    )
                }
        # Extract optional appointment information
        # during the initial booking request.
        if intent == "book_appointment":

            optional_fields = {
                "duration_minutes",
                "appointment_type"
            }

            optional_prompt = f"""
You extract optional fields for a healthcare appointment booking.

Read the user's message carefully.

USER MESSAGE:
{user_message}

Extract these fields:
1. appointment_type: the consultation or appointment purpose.
2. duration_minutes: the appointment duration in minutes.

IMPORTANT:
- If the user says "for a Neurology Consultation",
  appointment_type must be "Neurology Consultation".
- If the user explicitly mentions a duration, extract it as an integer.
- Do not invent a duration.
- If appointment_type is not explicitly mentioned, use null.
- Return only the optional fields.

Example:
User message: Book an appointment for patient 2 with doctor 2
on 2026-12-22 at 10:00 AM for a Neurology Consultation.

Output:
{{"arguments": {{"appointment_type": "Neurology Consultation"}}}}

JSON output only.
"""

            optional_result = self.llm.generate_json(
                prompt=optional_prompt,
                schema=FOLLOWUP_SCHEMA
            )

            optional_arguments = optional_result.get(
                "arguments",
                {}
            )

            if isinstance(optional_arguments, dict):
                for field in optional_fields:
                    value = optional_arguments.get(field)

                    if value is not None and value != "":
                        arguments[field] = value

            arguments = self._normalize_arguments(arguments)

        return {
            "intent": intent,
            "arguments": arguments,
            "clarification_needed": result[
                "clarification_needed"
            ],
            "clarification_question": result[
                "clarification_question"
            ]
        }

    def extract_followup(
        self,
        user_message: str,
        intent: str,
        existing_arguments: dict
    ) -> dict:
        """
        Extract missing or corrected information from a follow-up message.
        """

        if (
            not isinstance(user_message, str)
            or not user_message.strip()
        ):
            raise ValueError("Follow-up message cannot be empty.")

        if intent not in REQUIRED_ARGUMENTS:
            raise ValueError("Unsupported conversation intent.")

        extracted_arguments = {}

        # ID extraction patterns.
        id_patterns = {
            "patient_id": (
                r"\bpatient(?:\s+id)?\s*"
                r"(?:is|:|#)?\s*(\d+)\b"
            ),
            "doctor_id": (
                r"\bdoctor(?:\s+id)?\s*"
                r"(?:is|:|#)?\s*(\d+)\b"
            ),
            "appointment_id": (
                r"\bappointment(?:\s+id)?\s*"
                r"(?:is|:|#)?\s*(\d+)\b"
            ),
            "log_id": (
                r"\blog(?:\s+id)?\s*"
                r"(?:is|:|#)?\s*(\d+)\b"
            ),
            "entity_id": (
                r"\bentity(?:\s+id)?\s*"
                r"(?:is|:|#)?\s*(\d+)\b"
            )
        }

        # Extract IDs even if the field was already collected.
        # This enables correction of previously supplied values.
        for field, pattern in id_patterns.items():
            match = re.search(
                pattern,
                user_message,
                re.IGNORECASE
            )

            if match:
                extracted_arguments[field] = int(
                    match.group(1)
                )

        # Extract appointment date/time.
        date_pattern = (
            r"\b(january|february|march|april|may|june|july|"
            r"august|september|october|november|december|"
            r"\d{1,4}[-/]\d{1,2}[-/]\d{1,4})\b"
        )

        if re.search(
            date_pattern,
            user_message,
            re.IGNORECASE
        ):
            prompt = f"""
Extract the appointment date and time from this message.

User message:
{user_message}

Return only the appointment_datetime field.

Do not invent dates or times.
If the date or time is missing, return null.
Use YYYY-MM-DD HH:MM:SS format.

Return JSON:
{{"arguments": {{"appointment_datetime": "value or null"}}}}
"""

            result = self.llm.generate_json(
                prompt=prompt,
                schema=FOLLOWUP_SCHEMA
            )

            arguments = result.get("arguments", {})

            if isinstance(arguments, dict):
                date_value = arguments.get(
                    "appointment_datetime"
                )

                if (
                    isinstance(date_value, str)
                    and date_value.strip()
                ):
                    extracted_arguments[
                        "appointment_datetime"
                    ] = date_value.strip()

        # Extract optional appointment information.
        if intent == "book_appointment":
            optional_fields = {
                "duration_minutes",
                "appointment_type"
            }

            prompt = f"""
Extract explicitly provided optional appointment information.

User message:
{user_message}

Return only these fields if explicitly provided:
- duration_minutes
- appointment_type

Do not invent values.
Return an empty arguments object if neither is provided.

JSON format:
{{"arguments": {{}}}}
"""

            optional_result = self.llm.generate_json(
                prompt=prompt,
                schema=FOLLOWUP_SCHEMA
            )

            optional_arguments = optional_result.get(
                "arguments",
                {}
            )

            if isinstance(optional_arguments, dict):
                for field in optional_fields:
                    value = optional_arguments.get(field)

                    if value is not None and value != "":
                        extracted_arguments[field] = value

        # Validate extracted values.
        return self._normalize_arguments(
            extracted_arguments
        )