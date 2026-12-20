from sqlalchemy import select

from app.models.document import Document
from app.repositories.base import BaseRepository


class DocumentRepository(BaseRepository[Document]):
    model = Document

    async def list_by_patient(
        self, patient_id: int, offset: int = 0, limit: int = 100
    ) -> list[Document]:
        stmt = (
            select(Document)
            .where(Document.patient_id == patient_id)
            .order_by(Document.uploaded_at.desc())
            .offset(offset)
            .limit(limit)
        )
        return list((await self.db.scalars(stmt)).all())
