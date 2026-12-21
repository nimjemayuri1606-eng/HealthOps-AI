from sqlalchemy.orm import Session

from src.models.patient import Patient
from src.schemas.patient import PatientCreate


class PatientService:

    @staticmethod
    def create_patient(db: Session, patient_data: PatientCreate):

        existing_patient = db.query(Patient).filter(
            Patient.email == str(patient_data.email)
        ).first()

        if existing_patient:
            raise ValueError("Patient with this email already exists.")

        patient = Patient(
            patient_name=patient_data.patient_name,
            email=str(patient_data.email),
            phone=patient_data.phone,
            date_of_birth=patient_data.date_of_birth
        )

        db.add(patient)
        db.commit()
        db.refresh(patient)

        return patient

    @staticmethod
    def get_patient_by_id(db: Session, patient_id: int):

        return db.query(Patient).filter(
            Patient.patient_id == patient_id
        ).first()

    @staticmethod
    def get_patient_by_email(db: Session, email: str):

        return db.query(Patient).filter(
            Patient.email == email
        ).first()

    @staticmethod
    def get_all_patients(db: Session):

        return db.query(Patient).order_by(
            Patient.patient_id
        ).all()