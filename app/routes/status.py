from fastapi import APIRouter

from app.models.status import Status
from app.settings.config import settings

router = APIRouter()


@router.get("/status")
async def get_status() -> Status:
    """Return the status of the API."""
    return Status(
        version=settings.VERSION,
        start_date=settings.START_API_DATE,
    )
