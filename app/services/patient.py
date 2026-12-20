from app.core.exceptions import EmailAlreadyExists, PatientNotFound
from app.models.patient import Patient
from app.repositories.patient import PatientRepository
from app.schemas.patient import PatientCreate, PatientUpdate


class PatientService:
    def __init__(self, patient_repo: PatientRepository) -> None:
        self.patient_repo = patient_repo

    def list_all(self, offset: int = 0, limit: int = 100) -> list[Patient]:
        return list(self.patient_repo.list(offset=offset, limit=limit))

    def get(self, patient_id: int) -> Patient:
        patient = self.patient_repo.get(patient_id)
        if patient is None:
            raise PatientNotFound()
        return patient

    def create(self, data: PatientCreate) -> Patient:
        if self.patient_repo.get_by_email(data.email):
            raise EmailAlreadyExists("Patient with this email already exists")
        return self.patient_repo.create(Patient(**data.model_dump()))

    def update(self, patient_id: int, data: PatientUpdate) -> Patient:
        patient = self.get(patient_id)
        payload = data.model_dump(exclude_unset=True)
        if "email" in payload and payload["email"] != patient.email:
            existing = self.patient_repo.get_by_email(payload["email"])
            if existing and existing.id != patient_id:
                raise EmailAlreadyExists("Patient with this email already exists")
        return self.patient_repo.update(patient, payload)

    def delete(self, patient_id: int) -> None:
        self.patient_repo.delete(self.get(patient_id))
