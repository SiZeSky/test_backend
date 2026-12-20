from fastapi import APIRouter, Depends, File, Form, Response, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.integrations.s3_storage import get_s3_storage
from app.models.user import User
from app.repositories.document import DocumentRepository
from app.repositories.medical_record import MedicalRecordRepository
from app.repositories.patient import PatientRepository
from app.schemas.document import DocumentRead
from app.services.document import DocumentService

router = APIRouter(tags=["documents"])


def _service(db: Session) -> DocumentService:
    return DocumentService(
        DocumentRepository(db),
        PatientRepository(db),
        MedicalRecordRepository(db),
        get_s3_storage(),
    )


@router.get("/documents", response_model=list[DocumentRead])
def list_documents(
    offset: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return _service(db).list_all(offset=offset, limit=limit)


@router.post("/patients/{patient_id}/documents", response_model=DocumentRead, status_code=201)
def upload_document(
    patient_id: int,
    file: UploadFile = File(...),
    medical_record_id: int | None = Form(None),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return _service(db).upload(patient_id, file, medical_record_id)


@router.get("/documents/{document_id}", response_model=DocumentRead)
def get_document(
    document_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return _service(db).get(document_id)


@router.delete("/documents/{document_id}", status_code=204)
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> Response:
    _service(db).delete(document_id)
    return Response(status_code=204)
