import sys
import json
import asyncio
from pathlib import Path

import streamlit as st

# Add HealthOps-AI project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from src.genai.assistant import HealthOpsAssistant
from src.genai.llm_client import QwenLLMClient


st.set_page_config(
    page_title="HealthOps AI",
    page_icon="🏥",
    layout="wide"
)


# --------------------------------------------------
# SESSION INITIALIZATION
# --------------------------------------------------

if "assistant" not in st.session_state:
    st.session_state.assistant = HealthOpsAssistant()

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_confirmation" not in st.session_state:
    st.session_state.pending_confirmation = None


assistant = st.session_state.assistant


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def format_value(value):
    """Format values for human-readable display."""

    if value is None:
        return "Not available"

    if isinstance(value, dict):
        return json.dumps(value, indent=2, default=str)

    if isinstance(value, list):
        return ", ".join(str(item) for item in value)

    return str(value)


def get_human_readable_response(response):
    """Convert assistant API response into user-friendly text."""

    status = response.get("status", "unknown")
    intent = response.get("intent", "")
    message = response.get("message", "")

    if status == "confirmation_required":

        arguments = response.get("arguments", {})

        if intent == "reschedule_appointment":

            return (
                "Your appointment rescheduling request is ready for review.\n\n"
                f"**Appointment ID:** "
                f"{arguments.get('appointment_id', 'N/A')}\n\n"
                f"**New Appointment Date & Time:** "
                f"{arguments.get('new_appointment_datetime', 'N/A')}\n\n"
                "Please review the details and choose "
                "**Confirm Operation** or **Reject Operation**."
            )

        return (
            "Your appointment request is ready for review.\n\n"
            f"**Patient ID:** {arguments.get('patient_id', 'N/A')}\n\n"
            f"**Doctor ID:** {arguments.get('doctor_id', 'N/A')}\n\n"
            f"**Appointment Date & Time:** "
            f"{arguments.get('appointment_datetime', 'N/A')}\n\n"
            f"**Duration:** "
            f"{arguments.get('duration_minutes', 30)} minutes\n\n"
            "Please review the details and choose "
            "**Confirm Operation** or **Reject Operation**."
        )

    if status == "clarification_required":
        return (
            "I need a little more information to proceed.\n\n"
            f"{message}"
        )

    if status == "conversation_in_progress":
        return (
            "Thank you. I have recorded the information.\n\n"
            f"{message}"
        )

    if status == "completed":

        if intent == "get_all_doctors":
            return "The doctor list was retrieved successfully."

        if intent == "get_all_patients":
            return "The patient list was retrieved successfully."

        if intent == "get_patient":
            return "Patient details were retrieved successfully."

        if intent == "get_doctor":
            return "Doctor details were retrieved successfully."

        if intent == "get_doctors_by_specialization":
            return (
                "Doctors matching the requested specialization "
                "were retrieved successfully."
            )

        if intent == "get_appointment":
            return "Appointment details were retrieved successfully."

        if intent == "get_patient_appointments":
            return "The patient's appointments were retrieved successfully."

        if intent == "get_all_audit_logs":
            return "Audit logs were retrieved successfully."

        if intent == "get_audit_log":
            return "The requested audit log was retrieved successfully."

        if intent == "get_entity_audit_logs":
            return "Entity audit logs were retrieved successfully."

        if intent == "book_appointment":
            return "The appointment was booked successfully."

        if intent == "cancel_appointment":
            return "The appointment was cancelled successfully."

        if intent == "reschedule_appointment":
            return "The appointment was rescheduled successfully."

        return "Your request was processed successfully."

    if status == "unsupported_request":
        return (
            "Sorry, I cannot process this request.\n\n"
            "Please try asking about patients, doctors, "
            "appointments, or audit logs."
        )

    if status == "invalid_request":
        return "Please enter a valid request."

    if status == "invalid_confirmation":
        return (
            "The confirmation token is invalid, expired, "
            "or has already been used."
        )

    if status == "confirmation_expired":
        return (
            "Your confirmation request has expired. "
            "Please submit the operation again."
        )

    if status == "error":
        return (
            "An error occurred while processing your request.\n\n"
            f"{message}"
        )

    if response.get("success"):
        return message or "Your request was processed successfully."

    return message or "Unable to process your request."


def display_result_details(response):
    """Display execution result in a readable format."""

    execution = response.get("execution", {})

    result = execution.get("result", {})

    agent_result = result.get("result", {})

    if not agent_result:
        agent_result = result

    if agent_result:

        st.subheader("📋 Result Details")

        if isinstance(agent_result, dict):

            for key, value in agent_result.items():

                readable_key = key.replace("_", " ").title()

                # Display appointments in a table
                if key == "appointments" and isinstance(value, list):

                    st.subheader("📅 Appointments")

                    if value:

                        import pandas as pd

                        appointments_df = pd.DataFrame(value)

                        total_appointments = len(appointments_df)

                        scheduled_count = (
                            appointments_df["appointment_status"]
                            .str.lower()
                            .eq("scheduled")
                            .sum()
                        )

                        cancelled_count = (
                            appointments_df["appointment_status"]
                            .str.lower()
                            .eq("cancelled")
                            .sum()
                        )

                        completed_count = (
                            appointments_df["appointment_status"]
                            .str.lower()
                            .eq("completed")
                            .sum()
                        )

                        st.subheader("📊 Appointment Overview")

                        col1, col2, col3, col4 = st.columns(4)

                        col1.metric(
                            "Total Appointments",
                            total_appointments
                        )

                        col2.metric(
                            "Scheduled",
                            scheduled_count
                        )

                        col3.metric(
                            "Cancelled",
                            cancelled_count
                        )

                        col4.metric(
                            "Completed",
                            completed_count
                        )

                        st.divider()

                        appointments_df = appointments_df.rename(
                            columns={
                                "appointment_id": "Appointment ID",
                                "patient_id": "Patient ID",
                                "doctor_id": "Doctor ID",
                                "appointment_datetime": "Appointment Date & Time",
                                "duration_minutes": "Duration (Minutes)",
                                "appointment_status": "Status",
                                "appointment_type": "Appointment Type",
                                "created_at": "Created At"
                            }
                        )

                        st.table(appointments_df)

                    else:
                        st.info("No appointments found.")

                elif isinstance(value, (dict, list)):

                    with st.expander(readable_key):
                        st.json(value)

                else:

                    st.write(
                        f"**{readable_key}:** "
                        f"{format_value(value)}"
                    )

        elif isinstance(agent_result, list):

            st.dataframe(
                agent_result,
                use_container_width=True
            )

        else:

            st.write(format_value(agent_result))


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.title("🏥 HealthOps AI")

    st.caption(
        "MCP-Powered Healthcare Operations Assistant"
    )

    st.divider()

    st.subheader("System Status")

    try:
        ollama_client = QwenLLMClient()
        ollama_status = ollama_client.health_check()
    except Exception:
        ollama_status = False

    if ollama_status:
        st.success("Qwen 2.5 3B: Connected")
    else:
        st.error("Qwen: Disconnected")

    system_status = assistant.orchestrator.get_system_status()

    st.success("Multi-Agent System: Ready")

    st.write(
        f"**Registered Agents:** "
        f"{system_status['total_agents']}"
    )

    for agent in system_status["agents"]:
        st.write(f"• {agent}")

    st.divider()

    if st.button("Clear Chat", use_container_width=True):

        st.session_state.messages = []
        st.session_state.pending_confirmation = None

        st.rerun()

    st.caption("Powered by Qwen 2.5 3B + Ollama")


# --------------------------------------------------
# MAIN HEADER
# --------------------------------------------------

st.title("🏥 HealthOps AI Assistant")

st.markdown(
    "Your intelligent healthcare operations assistant "
    "powered by Generative AI and Multi-Agent Architecture."
)

st.divider()


# --------------------------------------------------
# DISPLAY CHAT HISTORY
# --------------------------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("debug"):

            with st.expander("🔍 Debug Details"):

                st.json(message["debug"])


# --------------------------------------------------
# DISPLAY PENDING CONFIRMATION
# --------------------------------------------------

if st.session_state.pending_confirmation:

    pending = st.session_state.pending_confirmation

    st.warning(
        "⚠️ Confirmation required for appointment operation."
    )

    st.markdown("### Appointment Details")

    arguments = pending["arguments"]
    pending_intent = pending["intent"]

    if pending_intent == "reschedule_appointment":

        st.write(
            f"**Appointment ID:** "
            f"{arguments.get('appointment_id', 'N/A')}"
        )

        st.write(
            f"**New Appointment Date & Time:** "
            f"{arguments.get('new_appointment_datetime', 'N/A')}"
        )

    else:

        st.write(
            f"**Patient ID:** "
            f"{arguments.get('patient_id', 'N/A')}"
        )

        st.write(
            f"**Doctor ID:** "
            f"{arguments.get('doctor_id', 'N/A')}"
        )

        st.write(
            f"**Appointment Date & Time:** "
            f"{arguments.get('appointment_datetime', 'N/A')}"
        )

        st.write(
            f"**Duration:** "
            f"{arguments.get('duration_minutes', 30)} minutes"
        )

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "✅ Confirm Operation",
            type="primary",
            use_container_width=True
        ):

            with st.spinner(
                "Executing confirmed operation..."
            ):

                result = asyncio.run(
                    assistant.confirm_action(
                        pending["confirmation_token"]
                    )
                )

            response_text = get_human_readable_response(result)

            st.session_state.messages.append({
                "role": "assistant",
                "content": response_text,
                "debug": result
            })

            st.session_state.pending_confirmation = None

            st.rerun()

    with col2:

        if st.button(
            "❌ Reject Operation",
            use_container_width=True
        ):

            st.session_state.messages.append({
                "role": "assistant",
                "content": (
                    "The operation was rejected. "
                    "No changes were made."
                )
            })

            st.session_state.pending_confirmation = None

            st.rerun()


# --------------------------------------------------
# CHAT INPUT
# --------------------------------------------------

user_input = st.chat_input(
    "Ask HealthOps AI something..."
)


if user_input:

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):

        with st.spinner(
            "Qwen is processing your request..."
        ):

            response = asyncio.run(
                assistant.process_message(user_input)
            )

            response_text = get_human_readable_response(
                response
            )

            if response["status"] == "confirmation_required":

                st.session_state.pending_confirmation = {
                    "confirmation_token": response[
                        "confirmation_token"
                    ],
                    "intent": response["intent"],
                    "arguments": response["arguments"]
                }

                st.warning(
                    "⚠️ Please review the appointment details "
                    "below before confirming."
                )

                arguments = response["arguments"]
                pending_intent = response["intent"]

                if pending_intent == "reschedule_appointment":

                    st.write(
                        f"**Appointment ID:** "
                        f"{arguments.get('appointment_id', 'N/A')}"
                    )

                    st.write(
                        f"**New Appointment Date & Time:** "
                        f"{arguments.get('new_appointment_datetime', 'N/A')}"
                    )

                else:

                    st.write(
                        f"**Patient ID:** "
                        f"{arguments.get('patient_id', 'N/A')}"
                    )

                    st.write(
                        f"**Doctor ID:** "
                        f"{arguments.get('doctor_id', 'N/A')}"
                    )

                    st.write(
                        f"**Appointment Date & Time:** "
                        f"{arguments.get('appointment_datetime', 'N/A')}"
                    )

                    st.write(
                        f"**Duration:** "
                        f"{arguments.get('duration_minutes', 30)} minutes"
                    )

            elif response["status"] == "completed":

                display_result_details(response)

            st.markdown(response_text)

            with st.expander("🔍 Debug Details"):

                st.json(response)

    st.session_state.messages.append({
        "role": "assistant",
        "content": response_text,
        "debug": response
    })

    # Refresh the UI to display confirmation buttons
    if response["status"] == "confirmation_required":
        st.rerun()