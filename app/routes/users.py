from fastapi import APIRouter, Depends
from starlette import status
from starlette.responses import Response

from app.dependencies import get_user_service
from app.models.user import UserCreate
from app.services.user_service import UserService

router = APIRouter(prefix="/users/register")


@router.post("")
async def register_user(
    create_user: UserCreate,
    user_service: UserService = Depends(get_user_service),
) -> Response:
    await user_service.create(
        create_user.email,
        create_user.hash_password,
    )
    return Response(status_code=status.HTTP_201_CREATED)
