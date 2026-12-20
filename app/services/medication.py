from app.core.exceptions import BadRequestError
from app.integrations.medication_adapter import MedicationProvider
from app.schemas.medication import MedicationRead


class MedicationService:
    def __init__(self, provider: MedicationProvider) -> None:
        self.provider = provider

    async def search(self, query: str, limit: int = 10) -> list[MedicationRead]:
        query = (query or "").strip()
        if not query:
            raise BadRequestError("Search query must not be empty")
        medications = await self.provider.search(query, limit=limit)
        return [
            MedicationRead(
                name=m.name,
                rxcui=m.rxcui,
                synonym=m.synonym,
                source=m.source,
            )
            for m in medications
        ]
