from fastapi import APIRouter, Depends, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_db
from app.models.user import User
from app.repositories.doctor import DoctorRepository
from app.schemas.doctor import DoctorCreate, DoctorRead, DoctorUpdate
from app.services.doctor import DoctorService

router = APIRouter(prefix="/doctors", tags=["doctors"])


@router.get("", response_model=list[DoctorRead])
async def list_doctors(
    offset: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await DoctorService(DoctorRepository(db)).list_all(offset=offset, limit=limit)


@router.get("/{doctor_id}", response_model=DoctorRead)
async def get_doctor(
    doctor_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await DoctorService(DoctorRepository(db)).get(doctor_id)


@router.post("", response_model=DoctorRead, status_code=201)
async def create_doctor(
    data: DoctorCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await DoctorService(DoctorRepository(db)).create(data)


@router.put("/{doctor_id}", response_model=DoctorRead)
async def update_doctor(
    doctor_id: int,
    data: DoctorUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await DoctorService(DoctorRepository(db)).update(doctor_id, data)


@router.delete("/{doctor_id}", status_code=204)
async def delete_doctor(
    doctor_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> Response:
    await DoctorService(DoctorRepository(db)).delete(doctor_id)
    return Response(status_code=204)
