from app.core.exceptions import EmailAlreadyExists, PatientNotFound
from app.models.patient import Patient
from app.repositories.patient import PatientRepository
from app.schemas.patient import PatientCreate, PatientUpdate


class PatientService:
    def __init__(self, patient_repo: PatientRepository) -> None:
        self.patient_repo = patient_repo

    async def list_all(self, offset: int = 0, limit: int = 100) -> list[Patient]:
        return list(await self.patient_repo.list(offset=offset, limit=limit))

    async def get(self, patient_id: int) -> Patient:
        patient = await self.patient_repo.get(patient_id)
        if patient is None:
            raise PatientNotFound()
        return patient

    async def create(self, data: PatientCreate) -> Patient:
        if await self.patient_repo.get_by_email(data.email):
            raise EmailAlreadyExists("Patient with this email already exists")
        return await self.patient_repo.create(Patient(**data.model_dump()))

    async def update(self, patient_id: int, data: PatientUpdate) -> Patient:
        patient = await self.get(patient_id)
        payload = data.model_dump(exclude_unset=True)
        if "email" in payload and payload["email"] != patient.email:
            existing = await self.patient_repo.get_by_email(payload["email"])
            if existing and existing.id != patient_id:
                raise EmailAlreadyExists("Patient with this email already exists")
        return await self.patient_repo.update(patient, payload)

    async def delete(self, patient_id: int) -> None:
        await self.patient_repo.delete(await self.get(patient_id))
