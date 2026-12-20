from sqlalchemy import select

from app.models.patient import Patient
from app.repositories.base import BaseRepository


class PatientRepository(BaseRepository[Patient]):
    model = Patient

    def get_by_email(self, email: str) -> Patient | None:
        return self.db.scalar(select(Patient).where(Patient.email == email))
