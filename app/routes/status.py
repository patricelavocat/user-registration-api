from fastapi import APIRouter
from starlette.requests import Request

from app import limiter
from app.models.status import Status
from app.settings.config import settings

router = APIRouter()


@router.get("/status")
@limiter.limit("1/second")
async def get_status(request: Request) -> Status:
    """Return the status of the API."""
    return Status(
        version=settings.VERSION,
        start_date=settings.START_API_DATE,
    )
