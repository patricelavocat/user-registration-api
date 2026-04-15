from fastapi import APIRouter
from starlette import status
from starlette.requests import Request

from app import limiter
from app.models.status import Status
from app.routes.documentation.errors import doc_error_429, doc_error_500
from app.settings.config import settings

router = APIRouter()


@router.get(
    "/status",
    response_model=Status,
    status_code=status.HTTP_200_OK,
    summary="Get API status",
    description="""
    Retrieve the current status of the API.
    Returns the API version and the start date of the service.

    **Rate limit:** 1 request per second
    """,
    responses={
        200: {
            "description": "API status retrieved successfully",
            "content": {
                "application/json": {
                    "example": {"version": "1.0.0", "startDate": "2026-04-15T15:00:00"}
                }
            },
        },
        **doc_error_429(),
        **doc_error_500(),
    },
)
@limiter.limit("1/second")
async def get_status(request: Request) -> Status:
    """Return the status of the API."""
    return Status(
        version=settings.VERSION,
        start_date=settings.START_API_DATE,
    )
