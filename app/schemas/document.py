from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class DocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    medical_record_id: Optional[int] = None
    filename: str
    content_type: Optional[str] = None
    size: Optional[int] = None
    uploaded_at: datetime
    url: Optional[str] = None
