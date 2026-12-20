import io
import uuid

from fastapi import UploadFile

from app.core.exceptions import DocumentNotFound, MedicalRecordNotFound, PatientNotFound
from app.integrations.s3_storage import S3Storage
from app.models.document import Document
from app.repositories.document import DocumentRepository
from app.repositories.medical_record import MedicalRecordRepository
from app.repositories.patient import PatientRepository
from app.schemas.document import DocumentRead


class DocumentService:
    def __init__(
        self,
        document_repo: DocumentRepository,
        patient_repo: PatientRepository,
        medical_record_repo: MedicalRecordRepository,
        storage: S3Storage,
    ) -> None:
        self.document_repo = document_repo
        self.patient_repo = patient_repo
        self.medical_record_repo = medical_record_repo
        self.storage = storage

    async def list_all(self, offset: int = 0, limit: int = 100) -> list[DocumentRead]:
        documents = await self.document_repo.list(offset=offset, limit=limit)
        result = []
        for doc in documents:
            result.append(await self._to_read(doc))
        return result

    async def list_by_patient(
        self, patient_id: int, offset: int = 0, limit: int = 100
    ) -> list[DocumentRead]:
        if await self.patient_repo.get(patient_id) is None:
            raise PatientNotFound()
        documents = await self.document_repo.list_by_patient(patient_id, offset=offset, limit=limit)
        result = []
        for doc in documents:
            result.append(await self._to_read(doc))
        return result

    async def get(self, document_id: int) -> DocumentRead:
        document = await self.document_repo.get(document_id)
        if document is None:
            raise DocumentNotFound()
        return await self._to_read(document)

    async def upload(
        self,
        patient_id: int,
        file: UploadFile,
        medical_record_id: int | None = None,
    ) -> DocumentRead:
        if await self.patient_repo.get(patient_id) is None:
            raise PatientNotFound()
        if medical_record_id is not None and await self.medical_record_repo.get(medical_record_id) is None:
            raise MedicalRecordNotFound()

        content = await file.read()
        filename = file.filename or "file"
        key = f"patients/{patient_id}/{uuid.uuid4().hex}-{filename}"

        await self.storage.ensure_bucket()
        await self.storage.upload_fileobj(io.BytesIO(content), key, file.content_type)

        document = Document(
            patient_id=patient_id,
            medical_record_id=medical_record_id,
            filename=filename,
            s3_key=key,
            content_type=file.content_type,
            size=len(content),
        )
        return await self._to_read(await self.document_repo.create(document))

    async def delete(self, document_id: int) -> None:
        document = await self.document_repo.get(document_id)
        if document is None:
            raise DocumentNotFound()
        await self.storage.delete(document.s3_key)
        await self.document_repo.delete(document)

    async def _to_read(self, document: Document) -> DocumentRead:
        url = await self.storage.presigned_url(document.s3_key)
        return DocumentRead(
            id=document.id,
            patient_id=document.patient_id,
            medical_record_id=document.medical_record_id,
            filename=document.filename,
            content_type=document.content_type,
            size=document.size,
            uploaded_at=document.uploaded_at,
            url=url,
        )
