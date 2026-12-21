from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class AppointmentBase(BaseModel):
    patient_id: int = Field(gt=0)
    doctor_id: int = Field(gt=0)
    appointment_datetime: datetime
    duration_minutes: int = Field(default=30, gt=0)
    appointment_type: str | None = None


class AppointmentCreate(AppointmentBase):
    pass


class AppointmentResponse(AppointmentBase):
    appointment_id: int
    appointment_status: Literal[
        "Scheduled",
        "Completed",
        "Cancelled"
    ]
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)

class AppointmentReschedule(BaseModel):
    appointment_datetime: datetime