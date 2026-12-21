from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    Enum,
    TIMESTAMP,
    text
)

from src.database.connection import Base


class Appointment(Base):
    __tablename__ = "appointments"

    appointment_id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    patient_id = Column(
        Integer,
        ForeignKey("patients.patient_id"),
        nullable=False
    )

    doctor_id = Column(
        Integer,
        ForeignKey("doctors.doctor_id"),
        nullable=False
    )

    appointment_datetime = Column(
        DateTime,
        nullable=False
    )

    duration_minutes = Column(
        Integer,
        default=30
    )

    appointment_status = Column(
        Enum("Scheduled", "Completed", "Cancelled"),
        default="Scheduled"
    )

    appointment_type = Column(
        String(100),
        nullable=True
    )

    created_at = Column(
        TIMESTAMP,
        server_default=text("CURRENT_TIMESTAMP")
    )