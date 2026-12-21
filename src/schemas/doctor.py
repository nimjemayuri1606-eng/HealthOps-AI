from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr


class DoctorBase(BaseModel):
    doctor_name: str
    specialization: str
    email: EmailStr
    available: bool = True


class DoctorCreate(DoctorBase):
    pass


class DoctorResponse(DoctorBase):
    doctor_id: int
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)