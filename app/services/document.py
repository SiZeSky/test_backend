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

    def list_all(self, offset: int = 0, limit: int = 100) -> list[DocumentRead]:
        documents = self.document_repo.list(offset=offset, limit=limit)
        return [self._to_read(doc) for doc in documents]

    def list_by_patient(self, patient_id: int, offset: int = 0, limit: int = 100) -> list[DocumentRead]:
        if self.patient_repo.get(patient_id) is None:
            raise PatientNotFound()
        documents = self.document_repo.list_by_patient(patient_id, offset=offset, limit=limit)
        return [self._to_read(doc) for doc in documents]

    def get(self, document_id: int) -> DocumentRead:
        document = self.document_repo.get(document_id)
        if document is None:
            raise DocumentNotFound()
        return self._to_read(document)

    def upload(
        self,
        patient_id: int,
        file: UploadFile,
        medical_record_id: int | None = None,
    ) -> DocumentRead:
        if self.patient_repo.get(patient_id) is None:
            raise PatientNotFound()
        if medical_record_id is not None and self.medical_record_repo.get(medical_record_id) is None:
            raise MedicalRecordNotFound()

        content = file.file.read()
        filename = file.filename or "file"
        key = f"patients/{patient_id}/{uuid.uuid4().hex}-{filename}"

        self.storage.ensure_bucket()
        self.storage.upload_fileobj(io.BytesIO(content), key, file.content_type)

        document = Document(
            patient_id=patient_id,
            medical_record_id=medical_record_id,
            filename=filename,
            s3_key=key,
            content_type=file.content_type,
            size=len(content),
        )
        return self._to_read(self.document_repo.create(document))

    def delete(self, document_id: int) -> None:
        document = self.document_repo.get(document_id)
        if document is None:
            raise DocumentNotFound()
        self.storage.delete(document.s3_key)
        self.document_repo.delete(document)

    def _to_read(self, document: Document) -> DocumentRead:
        return DocumentRead(
            id=document.id,
            patient_id=document.patient_id,
            medical_record_id=document.medical_record_id,
            filename=document.filename,
            content_type=document.content_type,
            size=document.size,
            uploaded_at=document.uploaded_at,
            url=self.storage.presigned_url(document.s3_key),
        )
