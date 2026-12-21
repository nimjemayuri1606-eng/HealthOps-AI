from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from src.models.appointment import Appointment
from src.models.patient import Patient
from src.models.doctor import Doctor
from src.models.audit_log import AuditLog
from src.schemas.appointment import AppointmentCreate


class AppointmentService:

    @staticmethod
    def create_appointment(
        db: Session,
        appointment_data: AppointmentCreate
    ):
        try:
            # ==========================================
            # 1. Validate appointment date and time using IST
            # ==========================================
            ist_timezone = ZoneInfo("Asia/Kolkata")

            current_time = datetime.now(
                ist_timezone
            ).replace(tzinfo=None)

            requested_start = appointment_data.appointment_datetime

            # Convert timezone-aware datetime to IST
            if requested_start.tzinfo is not None:
                requested_start = requested_start.astimezone(
                    ist_timezone
                ).replace(tzinfo=None)

            if requested_start <= current_time:
                raise ValueError(
                    "Appointment date and time must be in the future."
                )

            # ==========================================
            # 2. Check whether patient exists
            # ==========================================
            patient = db.query(Patient).filter(
                Patient.patient_id == appointment_data.patient_id
            ).first()

            if not patient:
                raise ValueError("Patient not found.")

            # ==========================================
            # 3. Check whether doctor exists
            # ==========================================
            doctor = db.query(Doctor).filter(
                Doctor.doctor_id == appointment_data.doctor_id
            ).first()

            if not doctor:
                raise ValueError("Doctor not found.")

            if not doctor.available:
                raise ValueError("Doctor is currently unavailable.")

            # ==========================================
            # 4. Calculate requested appointment end time
            # ==========================================
            requested_end = requested_start + timedelta(
                minutes=appointment_data.duration_minutes
            )

            # ==========================================
            # 5. Check existing scheduled appointments
            # ==========================================
            existing_appointments = db.query(Appointment).filter(
                Appointment.appointment_status == "Scheduled"
            ).filter(
                (
                    (Appointment.doctor_id == doctor.doctor_id) |
                    (Appointment.patient_id == patient.patient_id)
                )
            ).all()

            for existing in existing_appointments:

                existing_start = existing.appointment_datetime

                existing_end = existing_start + timedelta(
                    minutes=existing.duration_minutes
                )

                if (
                    requested_start < existing_end
                    and requested_end > existing_start
                ):
                    raise ValueError(
                        "Appointment slot conflicts with an existing booking."
                    )

            # ==========================================
            # 6. Create appointment
            # ==========================================
            appointment = Appointment(
                patient_id=appointment_data.patient_id,
                doctor_id=appointment_data.doctor_id,
                appointment_datetime=requested_start,
                duration_minutes=appointment_data.duration_minutes,
                appointment_status="Scheduled",
                appointment_type=appointment_data.appointment_type
            )

            db.add(appointment)
            db.flush()

            # ==========================================
            # 7. Create audit log
            # ==========================================
            audit_log = AuditLog(
                actor="system",
                action="APPOINTMENT_CREATED",
                entity_type="Appointment",
                entity_id=appointment.appointment_id,
                details={
                    "patient_id": appointment.patient_id,
                    "doctor_id": appointment.doctor_id,
                    "appointment_datetime": str(
                        appointment.appointment_datetime
                    ),
                    "appointment_status": "Scheduled"
                }
            )

            db.add(audit_log)

            # ==========================================
            # 8. Save appointment and audit log together
            # ==========================================
            db.commit()
            db.refresh(appointment)

            return appointment

        except Exception:
            db.rollback()
            raise

    @staticmethod
    def get_appointment_by_id(
        db: Session,
        appointment_id: int
    ):

        return db.query(Appointment).filter(
            Appointment.appointment_id == appointment_id
        ).first()

    @staticmethod
    def get_all_appointments(db: Session):
        """
        Retrieve all appointments from the database.
        """

        return db.query(Appointment).order_by(
            Appointment.appointment_datetime
        ).all()

    @staticmethod
    def get_patient_appointments(
        db: Session,
        patient_id: int
    ):

        return db.query(Appointment).filter(
            Appointment.patient_id == patient_id
        ).order_by(
            Appointment.appointment_datetime
        ).all()

    @staticmethod
    def cancel_appointment(
        db: Session,
        appointment_id: int
    ):

        try:
            appointment = db.query(Appointment).filter(
                Appointment.appointment_id == appointment_id
            ).first()

            if not appointment:
                raise ValueError("Appointment not found.")

            if appointment.appointment_status != "Scheduled":
                raise ValueError(
                    "Only scheduled appointments can be cancelled."
                )

            appointment.appointment_status = "Cancelled"

            # Create audit log
            audit_log = AuditLog(
                actor="system",
                action="APPOINTMENT_CANCELLED",
                entity_type="Appointment",
                entity_id=appointment.appointment_id,
                details={
                    "patient_id": appointment.patient_id,
                    "doctor_id": appointment.doctor_id,
                    "appointment_status": "Cancelled"
                }
            )

            db.add(audit_log)

            # Save cancellation and audit log together
            db.commit()
            db.refresh(appointment)

            return appointment

        except Exception:
            db.rollback()
            raise
    @staticmethod
    def reschedule_appointment(
        db: Session,
        appointment_id: int,
        new_appointment_datetime
    ):
        try:
            # ==========================================
            # 1. Validate appointment date and time using IST
            # ==========================================
            ist_timezone = ZoneInfo("Asia/Kolkata")

            current_time = datetime.now(
                ist_timezone
            ).replace(tzinfo=None)

            # Convert string to datetime if necessary
            if isinstance(new_appointment_datetime, str):
                requested_start = datetime.fromisoformat(
                    new_appointment_datetime
                )
            else:
                requested_start = new_appointment_datetime

            # Convert timezone-aware datetime to IST
            if requested_start.tzinfo is not None:
                requested_start = requested_start.astimezone(
                    ist_timezone
                ).replace(tzinfo=None)

            if requested_start <= current_time:
                raise ValueError(
                    "New appointment date and time must be in the future."
                )

            # ==========================================
            # 2. Retrieve existing appointment
            # ==========================================
            appointment = db.query(Appointment).filter(
                Appointment.appointment_id == appointment_id
            ).first()

            if not appointment:
                raise ValueError("Appointment not found.")

            if appointment.appointment_status != "Scheduled":
                raise ValueError(
                    "Only scheduled appointments can be rescheduled."
                )

            # Store old appointment datetime for audit logging
            old_appointment_datetime = (
                appointment.appointment_datetime
            )

            # ==========================================
            # 3. Calculate requested end time
            # ==========================================
            requested_end = requested_start + timedelta(
                minutes=appointment.duration_minutes
            )

            # ==========================================
            # 4. Check scheduling conflicts
            # ==========================================
            existing_appointments = db.query(Appointment).filter(
                Appointment.appointment_status == "Scheduled"
            ).filter(
                Appointment.appointment_id != appointment_id
            ).filter(
                (
                    (Appointment.doctor_id == appointment.doctor_id) |
                    (Appointment.patient_id == appointment.patient_id)
                )
            ).all()

            for existing in existing_appointments:

                existing_start = existing.appointment_datetime

                existing_end = existing_start + timedelta(
                    minutes=existing.duration_minutes
                )

                if (
                    requested_start < existing_end
                    and requested_end > existing_start
                ):
                    raise ValueError(
                        "New appointment slot conflicts with an existing booking."
                    )

            # ==========================================
            # 5. Update appointment datetime
            # ==========================================
            appointment.appointment_datetime = requested_start

            # ==========================================
            # 6. Create audit log
            # ==========================================
            audit_log = AuditLog(
                actor="system",
                action="APPOINTMENT_RESCHEDULED",
                entity_type="Appointment",
                entity_id=appointment.appointment_id,
                details={
                    "patient_id": appointment.patient_id,
                    "doctor_id": appointment.doctor_id,
                    "old_appointment_datetime": str(
                        old_appointment_datetime
                    ),
                    "new_appointment_datetime": str(
                        requested_start
                    ),
                    "appointment_status": appointment.appointment_status
                }
            )

            db.add(audit_log)

            # ==========================================
            # 7. Commit appointment and audit log together
            # ==========================================
            db.commit()
            db.refresh(appointment)

            return appointment

        except Exception:
            db.rollback()
            raise