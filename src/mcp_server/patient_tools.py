import logging

from sqlalchemy.exc import SQLAlchemyError

from src.database.connection import SessionLocal
from src.services.patient_service import PatientService


logger = logging.getLogger(__name__)


def register_patient_tools(mcp):

    # MCP Tool 1: Get patient by ID
    @mcp.tool()
    def get_patient(patient_id: int) -> dict:
        """
        Retrieve patient information using the patient ID.

        Args:
            patient_id: Unique patient identification number.

        Returns:
            Patient information or an error message.
        """

        if patient_id <= 0:
            return {
                "success": False,
                "message": "Patient ID must be greater than zero."
            }

        db = SessionLocal()

        try:
            patient = PatientService.get_patient_by_id(
                db,
                patient_id
            )

            if not patient:
                return {
                    "success": False,
                    "message": "Patient not found."
                }

            return {
                "success": True,
                "patient": {
                    "patient_id": patient.patient_id,
                    "patient_name": patient.patient_name,
                    "email": patient.email,
                    "phone": patient.phone,
                    "date_of_birth": (
                        patient.date_of_birth.isoformat()
                        if patient.date_of_birth else None
                    ),
                    "created_at": (
                        patient.created_at.isoformat()
                        if patient.created_at else None
                    )
                }
            }

        except SQLAlchemyError:
            logger.exception("Database error while retrieving patient.")

            return {
                "success": False,
                "message": "Unable to retrieve patient information."
            }

        finally:
            db.close()

    # MCP Tool 2: Get all patients
    @mcp.tool()
    def get_all_patients() -> dict:
        """
        Retrieve all patient records from the HealthOps AI database.

        Returns:
            List of patient records.
        """

        db = SessionLocal()

        try:
            patients = PatientService.get_all_patients(db)

            patient_records = [
                {
                    "patient_id": patient.patient_id,
                    "patient_name": patient.patient_name,
                    "email": patient.email
                }
                for patient in patients
            ]

            return {
                "success": True,
                "total_patients": len(patient_records),
                "patients": patient_records
            }

        except SQLAlchemyError:
            logger.exception("Database error while retrieving patients.")

            return {
                "success": False,
                "message": "Unable to retrieve patient records."
            }

        finally:
            db.close()