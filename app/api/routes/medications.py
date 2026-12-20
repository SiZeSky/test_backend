from fastapi import APIRouter, Depends, Query

from app.api.deps import get_current_user
from app.integrations.medication_adapter import get_medication_provider
from app.models.user import User
from app.schemas.medication import MedicationRead
from app.services.medication import MedicationService

router = APIRouter(prefix="/medications", tags=["medications"])


@router.get("/search", response_model=list[MedicationRead])
async def search_medications(
    query: str = Query(..., min_length=1, max_length=200),
    limit: int = Query(10, ge=1, le=50),
    _: User = Depends(get_current_user),
):
    return await MedicationService(get_medication_provider()).search(query, limit=limit)
