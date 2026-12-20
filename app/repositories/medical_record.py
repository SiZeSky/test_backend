from sqlalchemy import select

from app.models.medical_record import MedicalRecord
from app.repositories.base import BaseRepository


class MedicalRecordRepository(BaseRepository[MedicalRecord]):
    model = MedicalRecord

    async def list_by_patient(
        self, patient_id: int, offset: int = 0, limit: int = 100
    ) -> list[MedicalRecord]:
        stmt = (
            select(MedicalRecord)
            .where(MedicalRecord.patient_id == patient_id)
            .order_by(MedicalRecord.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        return list((await self.db.scalars(stmt)).all())
