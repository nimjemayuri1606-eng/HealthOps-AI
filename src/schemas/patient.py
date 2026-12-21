from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, EmailStr


class PatientBase(BaseModel):
    patient_name: str
    email: EmailStr
    phone: str | None = None
    date_of_birth: date | None = None


class PatientCreate(PatientBase):
    pass


class PatientResponse(PatientBase):
    patient_id: int
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)