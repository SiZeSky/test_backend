from pydantic import BaseModel


class MedicationRead(BaseModel):
    name: str
    rxcui: str | None = None
    synonym: str | None = None
    source: str
