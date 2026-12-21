import logging

logger = logging.getLogger(__name__)

from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from src.database.connection import SessionLocal
from src.schemas.appointment import (
    AppointmentCreate,
    AppointmentReschedule
)
from src.services.appointment_service import AppointmentService

logger = logging.getLogger(__name__)


def serialize_appointment(appointment):
    return {
        "appointment_id": appointment.appointment_id,
        "patient_id": appointment.patient_id,
        "doctor_id": appointment.doctor_id,
        "appointment_datetime": (
            appointment.appointment_datetime.isoformat()
            if appointment.appointment_datetime else None
        ),
        "duration_minutes": appointment.duration_minutes,
        "appointment_status": appointment.appointment_status,
        "appointment_type": appointment.appointment_type,
        "created_at": (
            appointment.created_at.isoformat()
            if appointment.created_at else None
        )
    }


def register_appointment_tools(mcp):

    @mcp.tool()
    def book_appointment(
        patient_id: int,
        doctor_id: int,
        appointment_datetime: str,
        duration_minutes: int = 30,
        appointment_type: str | None = None
    ) -> dict:
        """
        Book an appointment for a patient with a doctor.

        The appointment service validates patient and doctor existence,
        doctor availability, and scheduling conflicts.

        Args:
            patient_id: Unique patient ID.
            doctor_id: Unique doctor ID.
            appointment_datetime: Appointment date and time in ISO 8601 format.
            duration_minutes: Appointment duration in minutes.
            appointment_type: Optional appointment category.
        """

        db = SessionLocal()

        try:
            appointment_data = AppointmentCreate(
                patient_id=patient_id,
                doctor_id=doctor_id,
                appointment_datetime=appointment_datetime,
                duration_minutes=duration_minutes,
                appointment_type=appointment_type
            )

            appointment = AppointmentService.create_appointment(
                db,
                appointment_data
            )

            return {
                "success": True,
                "message": "Appointment booked successfully.",
                "appointment": serialize_appointment(appointment)
            }

        except (ValueError, ValidationError) as exc:
            return {
                "success": False,
                "message": str(exc)
            }

        except SQLAlchemyError:
            logger.exception("Database error while booking appointment.")

            return {
                "success": False,
                "message": "Unable to book appointment due to a database error."
            }

        finally:
            db.close()

    @mcp.tool()
    def reschedule_appointment(
        appointment_id: int,
        new_appointment_datetime: str
    ) -> dict:
        """
        Reschedule an existing appointment.

        Args:
            appointment_id: Unique ID of the appointment.
            new_appointment_datetime: New appointment date and time
                                      in ISO 8601 format.
        """

        db = SessionLocal()

        try:
            logger.info(
                "Starting appointment rescheduling. "
                "Appointment ID: %s, New datetime: %s",
                appointment_id,
                new_appointment_datetime
            )

            # ==========================================
            # 1. Validate appointment ID
            # ==========================================

            if appointment_id <= 0:
                raise ValueError(
                    "Appointment ID must be greater than zero."
                )

            # ==========================================
            # 2. Validate new date and time
            # ==========================================

            if not new_appointment_datetime:
                raise ValueError(
                    "New appointment date and time are required."
                )

            # ==========================================
            # 3. Execute rescheduling service
            # ==========================================

            appointment = (
                AppointmentService.reschedule_appointment(
                    db,
                    appointment_id,
                    new_appointment_datetime
                )
            )

            # ==========================================
            # 4. Return success response
            # ==========================================

            logger.info(
                "Appointment rescheduled successfully. "
                "Appointment ID: %s",
                appointment_id
            )

            return {
                "success": True,
                "message": (
                    "Appointment rescheduled successfully."
                ),
                "appointment": serialize_appointment(
                    appointment
                )
            }

        except (ValueError, ValidationError) as exc:

            logger.warning(
                "Rescheduling validation failed: %s",
                str(exc)
            )

            return {
                "success": False,
                "message": str(exc)
            }

        except SQLAlchemyError as exc:

            logger.exception(
                "Database error during appointment rescheduling."
            )

            return {
                "success": False,
                "message": (
                    "Database error during rescheduling: "
                    + str(exc)
                )
            }

        except Exception as exc:

            logger.exception(
                "Unexpected error in MCP reschedule_appointment."
            )

            return {
                "success": False,
                "message": (
                    "Unexpected error during rescheduling: "
                    + str(exc)
                )
            }

        finally:
            db.close()

    @mcp.tool()
    def get_all_appointments() -> dict:
        """
        Retrieve all appointments from the database.
        """

        db = SessionLocal()

        try:
            appointments = AppointmentService.get_all_appointments(db)

            records = [
                serialize_appointment(appointment)
                for appointment in appointments
            ]

            return {
                "success": True,
                "total_appointments": len(records),
                "appointments": records
            }

        except SQLAlchemyError:
            logger.exception(
                "Database error while retrieving all appointments."
            )

            return {
                "success": False,
                "message": "Unable to retrieve all appointments."
            }

        finally:
            db.close()
    @mcp.tool()
    def get_patient_appointments(patient_id: int) -> dict:
        """
        Retrieve all appointments associated with a patient.

        Args:
            patient_id: Unique patient ID.
        """

        if patient_id <= 0:
            return {
                "success": False,
                "message": "Patient ID must be greater than zero."
            }

        db = SessionLocal()

        try:
            appointments = AppointmentService.get_patient_appointments(
                db,
                patient_id
            )

            records = [
                serialize_appointment(appointment)
                for appointment in appointments
            ]

            return {
                "success": True,
                "patient_id": patient_id,
                "total_appointments": len(records),
                "appointments": records
            }

        except SQLAlchemyError:
            logger.exception(
                "Database error while retrieving patient appointments."
            )

            return {
                "success": False,
                "message": "Unable to retrieve patient appointments."
            }

        finally:
            db.close()
    
    


    @mcp.tool()
    def cancel_appointment(appointment_id: int) -> dict:
        """
        Cancel a scheduled appointment.

        Cancellation is recorded in the audit log.

        Args:
            appointment_id: Unique appointment ID.
        """

        if appointment_id <= 0:
            return {
                "success": False,
                "message": "Appointment ID must be greater than zero."
            }

        db = SessionLocal()

        try:
            appointment = AppointmentService.cancel_appointment(
                db,
                appointment_id
            )

            return {
                "success": True,
                "message": "Appointment cancelled successfully.",
                "appointment": serialize_appointment(appointment)
            }

        except ValueError as exc:
            return {
                "success": False,
                "message": str(exc)
            }

        except SQLAlchemyError:
            logger.exception("Database error while cancelling appointment.")

            return {
                "success": False,
                "message": "Unable to cancel appointment."
            }

        finally:
            db.close()