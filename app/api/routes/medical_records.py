from fastapi import APIRouter, Depends, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_db
from app.models.user import User
from app.repositories.doctor import DoctorRepository
from app.repositories.medical_record import MedicalRecordRepository
from app.repositories.patient import PatientRepository
from app.schemas.medical_record import MedicalRecordCreate, MedicalRecordRead, MedicalRecordUpdate
from app.services.medical_record import MedicalRecordService

router = APIRouter(prefix="/medical-records", tags=["medical-records"])


def _service(db: AsyncSession) -> MedicalRecordService:
    return MedicalRecordService(
        MedicalRecordRepository(db),
        PatientRepository(db),
        DoctorRepository(db),
    )


@router.get("", response_model=list[MedicalRecordRead])
async def list_records(
    offset: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await _service(db).list_all(offset=offset, limit=limit)


@router.get("/{record_id}", response_model=MedicalRecordRead)
async def get_record(
    record_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await _service(db).get(record_id)


@router.post("", response_model=MedicalRecordRead, status_code=201)
async def create_record(
    data: MedicalRecordCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await _service(db).create(data)


@router.put("/{record_id}", response_model=MedicalRecordRead)
async def update_record(
    record_id: int,
    data: MedicalRecordUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await _service(db).update(record_id, data)


@router.delete("/{record_id}", status_code=204)
async def delete_record(
    record_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> Response:
    await _service(db).delete(record_id)
    return Response(status_code=204)
