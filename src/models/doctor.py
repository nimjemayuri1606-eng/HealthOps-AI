from sqlalchemy import Column, Integer, String, Boolean, TIMESTAMP, text
from src.database.connection import Base


class Doctor(Base):
    __tablename__ = "doctors"

    doctor_id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    doctor_name = Column(String(100), nullable=False)

    specialization = Column(String(100), nullable=False)

    email = Column(String(150), unique=True, nullable=False)

    available = Column(
        Boolean,
        nullable=True,
        server_default=text("1")
    )

    created_at = Column(
        TIMESTAMP,
        server_default=text("CURRENT_TIMESTAMP")
    )