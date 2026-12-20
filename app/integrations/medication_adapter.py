from abc import ABC, abstractmethod
from typing import Any

import httpx
from pydantic import BaseModel

from app.config import settings
from app.core.exceptions import ExternalServiceError


class MedicationInfo(BaseModel):
    name: str
    rxcui: str | None = None
    synonym: str | None = None
    source: str


class MedicationProvider(ABC):
    """Port for medication data providers (Adapter pattern)."""

    @abstractmethod
    async def search(self, query: str, limit: int = 10) -> list[MedicationInfo]:
        raise NotImplementedError


class RxNavMedicationProvider(MedicationProvider):
    """Adapter around the RxNav (NIH) REST API."""

    def __init__(self, base_url: str, timeout: float = 10.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    async def search(self, query: str, limit: int = 10) -> list[MedicationInfo]:
        url = f"{self.base_url}/REST/drugs"
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(url, params={"name": query})
                response.raise_for_status()
                payload = response.json()
        except httpx.HTTPError as exc:
            raise ExternalServiceError(f"Medication API request failed: {exc}") from exc
        except ValueError as exc:
            raise ExternalServiceError("Medication API returned an invalid (non-JSON) response") from exc

        return self._parse(payload, limit)

    @staticmethod
    def _parse(payload: dict[str, Any], limit: int) -> list[MedicationInfo]:
        drug_group = payload.get("drugGroup") or {}
        concept_groups = drug_group.get("conceptGroup") or []

        results: list[MedicationInfo] = []
        seen: set[str] = set()
        for group in concept_groups:
            for prop in group.get("conceptProperties") or []:
                rxcui = str(prop.get("rxcui", "")) if prop.get("rxcui") is not None else ""
                name = prop.get("name", "")
                if not name or rxcui in seen:
                    continue
                seen.add(rxcui)
                results.append(
                    MedicationInfo(
                        name=name,
                        rxcui=rxcui or None,
                        synonym=prop.get("synonym"),
                        source="rxnav",
                    )
                )
                if len(results) >= limit:
                    return results
        return results


def get_medication_provider() -> MedicationProvider:
    return RxNavMedicationProvider(
        base_url=settings.MEDICATION_API_BASE_URL,
        timeout=settings.MEDICATION_API_TIMEOUT_SECONDS,
    )
