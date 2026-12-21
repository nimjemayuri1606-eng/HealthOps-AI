import logging

from sqlalchemy.exc import SQLAlchemyError

from src.database.connection import SessionLocal
from src.services.doctor_service import DoctorService

logger = logging.getLogger(__name__)


def register_doctor_tools(mcp):

    @mcp.tool()
    def get_doctor(doctor_id: int) -> dict:
        """
        Retrieve doctor information using the doctor ID.

        Args:
            doctor_id: Unique doctor identification number.
        """
        if doctor_id <= 0:
            return {
                "success": False,
                "message": "Doctor ID must be greater than zero."
            }

        db = SessionLocal()

        try:
            doctor = DoctorService.get_doctor_by_id(db, doctor_id)

            if not doctor:
                return {
                    "success": False,
                    "message": "Doctor not found."
                }

            return {
                "success": True,
                "doctor": {
                    "doctor_id": doctor.doctor_id,
                    "doctor_name": doctor.doctor_name,
                    "specialization": doctor.specialization,
                    "available": doctor.available
                }
            }

        except SQLAlchemyError:
            logger.exception("Database error while retrieving doctor.")

            return {
                "success": False,
                "message": "Unable to retrieve doctor information."
            }

        finally:
            db.close()

    @mcp.tool()
    def get_all_doctors() -> dict:
        """
        Retrieve all doctors registered in HealthOps AI.
        """
        db = SessionLocal()

        try:
            doctors = DoctorService.get_all_doctors(db)

            doctor_records = [
                {
                    "doctor_id": doctor.doctor_id,
                    "doctor_name": doctor.doctor_name,
                    "specialization": doctor.specialization,
                    "available": doctor.available
                }
                for doctor in doctors
            ]

            return {
                "success": True,
                "total_doctors": len(doctor_records),
                "doctors": doctor_records
            }

        except SQLAlchemyError:
            logger.exception("Database error while retrieving doctors.")

            return {
                "success": False,
                "message": "Unable to retrieve doctor records."
            }

        finally:
            db.close()

    @mcp.tool()
    def get_doctors_by_specialization(specialization: str) -> dict:
        """
        Find available doctors by medical specialization.

        Args:
            specialization: Medical specialization, such as Cardiology.
        """
        if not specialization or not specialization.strip():
            return {
                "success": False,
                "message": "Specialization cannot be empty."
            }

        db = SessionLocal()

        try:
            doctors = DoctorService.get_doctors_by_specialization(
                db,
                specialization.strip()
            )

            doctor_records = [
                {
                    "doctor_id": doctor.doctor_id,
                    "doctor_name": doctor.doctor_name,
                    "specialization": doctor.specialization,
                    "available": doctor.available
                }
                for doctor in doctors
            ]

            return {
                "success": True,
                "specialization": specialization.strip(),
                "total_doctors": len(doctor_records),
                "doctors": doctor_records
            }

        except SQLAlchemyError:
            logger.exception(
                "Database error while searching doctors by specialization."
            )

            return {
                "success": False,
                "message": "Unable to search doctors."
            }

        finally:
            db.close()