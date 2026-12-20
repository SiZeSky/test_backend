from app.core.exceptions import DoctorNotFound, EmailAlreadyExists
from app.models.doctor import Doctor
from app.repositories.doctor import DoctorRepository
from app.schemas.doctor import DoctorCreate, DoctorUpdate


class DoctorService:
    def __init__(self, doctor_repo: DoctorRepository) -> None:
        self.doctor_repo = doctor_repo

    def list_all(self, offset: int = 0, limit: int = 100) -> list[Doctor]:
        return list(self.doctor_repo.list(offset=offset, limit=limit))

    def get(self, doctor_id: int) -> Doctor:
        doctor = self.doctor_repo.get(doctor_id)
        if doctor is None:
            raise DoctorNotFound()
        return doctor

    def create(self, data: DoctorCreate) -> Doctor:
        if self.doctor_repo.get_by_email(data.email):
            raise EmailAlreadyExists("Doctor with this email already exists")
        return self.doctor_repo.create(Doctor(**data.model_dump()))

    def update(self, doctor_id: int, data: DoctorUpdate) -> Doctor:
        doctor = self.get(doctor_id)
        payload = data.model_dump(exclude_unset=True)
        if "email" in payload and payload["email"] != doctor.email:
            existing = self.doctor_repo.get_by_email(payload["email"])
            if existing and existing.id != doctor_id:
                raise EmailAlreadyExists("Doctor with this email already exists")
        return self.doctor_repo.update(doctor, payload)

    def delete(self, doctor_id: int) -> None:
        self.doctor_repo.delete(self.get(doctor_id))
