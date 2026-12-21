from sqlalchemy.orm import Session

from src.models.doctor import Doctor
from src.schemas.doctor import DoctorCreate


class DoctorService:

    @staticmethod
    def create_doctor(db: Session, doctor_data: DoctorCreate):

        existing_doctor = db.query(Doctor).filter(
            Doctor.email == str(doctor_data.email)
        ).first()

        if existing_doctor:
            raise ValueError("Doctor with this email already exists.")

        doctor = Doctor(
            doctor_name=doctor_data.doctor_name,
            specialization=doctor_data.specialization,
            email=str(doctor_data.email),
            available=doctor_data.available
        )

        db.add(doctor)
        db.commit()
        db.refresh(doctor)

        return doctor

    @staticmethod
    def get_doctor_by_id(db: Session, doctor_id: int):

        return db.query(Doctor).filter(
            Doctor.doctor_id == doctor_id
        ).first()

    @staticmethod
    def get_doctors_by_specialization(
        db: Session,
        specialization: str
    ):

        return db.query(Doctor).filter(
            Doctor.specialization.ilike(f"%{specialization}%"),
            Doctor.available == True
        ).all()

    @staticmethod
    def get_all_doctors(db: Session):

        return db.query(Doctor).order_by(
            Doctor.doctor_id
        ).all()