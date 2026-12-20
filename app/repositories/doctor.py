from sqlalchemy import select

from app.models.doctor import Doctor
from app.repositories.base import BaseRepository


class DoctorRepository(BaseRepository[Doctor]):
    model = Doctor

    async def get_by_email(self, email: str) -> Doctor | None:
        return await self.db.scalar(select(Doctor).where(Doctor.email == email))
