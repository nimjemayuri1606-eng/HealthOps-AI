from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.database.connection import get_db
from src.services.doctor_service import DoctorService
from src.schemas.doctor import DoctorCreate, DoctorResponse


router = APIRouter(
    prefix="/doctors",
    tags=["Doctors"]
)


@router.post(
    "/",
    response_model=DoctorResponse,
    status_code=status.HTTP_201_CREATED
)
def create_doctor(
    doctor_data: DoctorCreate,
    db: Session = Depends(get_db)
):
    try:
        return DoctorService.create_doctor(db, doctor_data)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        )


@router.get(
    "/",
    response_model=list[DoctorResponse]
)
def get_all_doctors(db: Session = Depends(get_db)):

    return DoctorService.get_all_doctors(db)


@router.get(
    "/{doctor_id}",
    response_model=DoctorResponse
)
def get_doctor(
    doctor_id: int,
    db: Session = Depends(get_db)
):

    doctor = DoctorService.get_doctor_by_id(db, doctor_id)

    if not doctor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor not found"
        )

    return doctor


@router.get(
    "/specialization/{specialization}",
    response_model=list[DoctorResponse]
)
def get_doctors_by_specialization(
    specialization: str,
    db: Session = Depends(get_db)
):

    return DoctorService.get_doctors_by_specialization(
        db,
        specialization
    )