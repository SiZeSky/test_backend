from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.appointment import Appointment, AppointmentStatus
from app.repositories.base import BaseRepository


class AppointmentRepository(BaseRepository[Appointment]):
    model = Appointment

    def _with_relations(self):
        return select(Appointment).options(
            selectinload(Appointment.doctor),
            selectinload(Appointment.patient),
        )

    def get_with_relations(self, id: int) -> Appointment | None:
        return self.db.scalar(self._with_relations().where(Appointment.id == id))

    def list_with_relations(self, offset: int = 0, limit: int = 100) -> list[Appointment]:
        stmt = (
            self._with_relations()
            .order_by(Appointment.start_time)
            .offset(offset)
            .limit(limit)
        )
        return list(self.db.scalars(stmt).all())

    def has_conflict(
        self,
        doctor_id: int,
        start_time: datetime,
        end_time: datetime,
        exclude_id: int | None = None,
    ) -> bool:
        stmt = select(Appointment.id).where(
            Appointment.doctor_id == doctor_id,
            Appointment.status == AppointmentStatus.SCHEDULED.value,
            Appointment.start_time < end_time,
            Appointment.end_time > start_time,
        )
        if exclude_id is not None:
            stmt = stmt.where(Appointment.id != exclude_id)
        return self.db.scalar(stmt) is not None
