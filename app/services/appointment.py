from datetime import datetime

from app.core.exceptions import (
    AppointmentNotFound,
    AppointmentTimeConflict,
    DoctorNotFound,
    InvalidAppointmentTime,
    PatientNotFound,
)
from app.models.appointment import Appointment, AppointmentStatus
from app.repositories.appointment import AppointmentRepository
from app.repositories.doctor import DoctorRepository
from app.repositories.patient import PatientRepository
from app.schemas.appointment import AppointmentCreate, AppointmentUpdate


class AppointmentService:
    def __init__(
        self,
        appointment_repo: AppointmentRepository,
        doctor_repo: DoctorRepository,
        patient_repo: PatientRepository,
    ) -> None:
        self.appointment_repo = appointment_repo
        self.doctor_repo = doctor_repo
        self.patient_repo = patient_repo

    async def list_all(self, offset: int = 0, limit: int = 100) -> list[Appointment]:
        return await self.appointment_repo.list_with_relations(offset=offset, limit=limit)

    async def get(self, appointment_id: int) -> Appointment:
        appointment = await self.appointment_repo.get_with_relations(appointment_id)
        if appointment is None:
            raise AppointmentNotFound()
        return appointment

    async def create(self, data: AppointmentCreate) -> Appointment:
        self._validate_times(data.start_time, data.end_time)
        await self._validate_participants(data.doctor_id, data.patient_id)
        await self._ensure_no_conflict(data.doctor_id, data.start_time, data.end_time)

        appointment = Appointment(
            doctor_id=data.doctor_id,
            patient_id=data.patient_id,
            start_time=data.start_time,
            end_time=data.end_time,
            status=AppointmentStatus.SCHEDULED.value,
            reason=data.reason,
        )
        created = await self.appointment_repo.create(appointment)
        return await self.appointment_repo.get_with_relations(created.id)

    async def update(self, appointment_id: int, data: AppointmentUpdate) -> Appointment:
        appointment = await self.appointment_repo.get(appointment_id)
        if appointment is None:
            raise AppointmentNotFound()

        payload = data.model_dump(exclude_unset=True)

        start_time = payload.get("start_time", appointment.start_time)
        end_time = payload.get("end_time", appointment.end_time)
        self._validate_times(start_time, end_time)
        await self._ensure_no_conflict(
            appointment.doctor_id,
            start_time,
            end_time,
            exclude_id=appointment_id,
        )

        if "status" in payload and payload["status"] is not None:
            payload["status"] = payload["status"].value

        await self.appointment_repo.update(appointment, payload)
        return await self.appointment_repo.get_with_relations(appointment_id)

    async def delete(self, appointment_id: int) -> None:
        appointment = await self.appointment_repo.get(appointment_id)
        if appointment is None:
            raise AppointmentNotFound()
        await self.appointment_repo.delete(appointment)

    def _validate_times(self, start_time: datetime, end_time: datetime) -> None:
        if start_time >= end_time:
            raise InvalidAppointmentTime()

    async def _validate_participants(self, doctor_id: int, patient_id: int) -> None:
        if await self.doctor_repo.get(doctor_id) is None:
            raise DoctorNotFound()
        if await self.patient_repo.get(patient_id) is None:
            raise PatientNotFound()

    async def _ensure_no_conflict(
        self,
        doctor_id: int,
        start_time: datetime,
        end_time: datetime,
        exclude_id: int | None = None,
    ) -> None:
        if await self.appointment_repo.has_conflict(doctor_id, start_time, end_time, exclude_id):
            raise AppointmentTimeConflict()
