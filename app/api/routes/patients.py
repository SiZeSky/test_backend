from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.models.user import User
from app.repositories.doctor import DoctorRepository
from app.repositories.medical_record import MedicalRecordRepository
from app.repositories.patient import PatientRepository
from app.schemas.medical_record import MedicalRecordRead
from app.schemas.patient import PatientCreate, PatientRead, PatientUpdate
from app.services.medical_record import MedicalRecordService
from app.services.patient import PatientService

router = APIRouter(prefix="/patients", tags=["patients"])


@router.get("", response_model=list[PatientRead])
def list_patients(
    offset: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return PatientService(PatientRepository(db)).list_all(offset=offset, limit=limit)


@router.get("/{patient_id}", response_model=PatientRead)
def get_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return PatientService(PatientRepository(db)).get(patient_id)


@router.post("", response_model=PatientRead, status_code=201)
def create_patient(
    data: PatientCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return PatientService(PatientRepository(db)).create(data)


@router.put("/{patient_id}", response_model=PatientRead)
def update_patient(
    patient_id: int,
    data: PatientUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return PatientService(PatientRepository(db)).update(patient_id, data)


@router.delete("/{patient_id}", status_code=204)
def delete_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> Response:
    PatientService(PatientRepository(db)).delete(patient_id)
    return Response(status_code=204)


@router.get("/{patient_id}/medical-records", response_model=list[MedicalRecordRead])
def get_patient_history(
    patient_id: int,
    offset: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return MedicalRecordService(
        MedicalRecordRepository(db),
        PatientRepository(db),
        DoctorRepository(db),
    ).get_patient_history(patient_id, offset=offset, limit=limit)
