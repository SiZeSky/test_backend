from app.core.exceptions import DoctorNotFound, MedicalRecordNotFound, PatientNotFound
from app.models.medical_record import MedicalRecord
from app.repositories.doctor import DoctorRepository
from app.repositories.medical_record import MedicalRecordRepository
from app.repositories.patient import PatientRepository
from app.schemas.medical_record import MedicalRecordCreate, MedicalRecordUpdate


class MedicalRecordService:
    def __init__(
        self,
        medical_record_repo: MedicalRecordRepository,
        patient_repo: PatientRepository,
        doctor_repo: DoctorRepository,
    ) -> None:
        self.medical_record_repo = medical_record_repo
        self.patient_repo = patient_repo
        self.doctor_repo = doctor_repo

    async def list_all(self, offset: int = 0, limit: int = 100) -> list[MedicalRecord]:
        return list(await self.medical_record_repo.list(offset=offset, limit=limit))

    async def get(self, record_id: int) -> MedicalRecord:
        record = await self.medical_record_repo.get(record_id)
        if record is None:
            raise MedicalRecordNotFound()
        return record

    async def get_patient_history(
        self, patient_id: int, offset: int = 0, limit: int = 100
    ) -> list[MedicalRecord]:
        if await self.patient_repo.get(patient_id) is None:
            raise PatientNotFound()
        return await self.medical_record_repo.list_by_patient(patient_id, offset=offset, limit=limit)

    async def create(self, data: MedicalRecordCreate) -> MedicalRecord:
        if await self.patient_repo.get(data.patient_id) is None:
            raise PatientNotFound()
        if data.doctor_id is not None and await self.doctor_repo.get(data.doctor_id) is None:
            raise DoctorNotFound()
        return await self.medical_record_repo.create(MedicalRecord(**data.model_dump()))

    async def update(self, record_id: int, data: MedicalRecordUpdate) -> MedicalRecord:
        record = await self.get(record_id)
        payload = data.model_dump(exclude_unset=True)
        if payload.get("doctor_id") is not None and await self.doctor_repo.get(payload["doctor_id"]) is None:
            raise DoctorNotFound()
        return await self.medical_record_repo.update(record, payload)

    async def delete(self, record_id: int) -> None:
        await self.medical_record_repo.delete(await self.get(record_id))
