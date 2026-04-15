from fastapi import APIRouter, BackgroundTasks, Depends
from starlette import status
from starlette.responses import Response

from app.dependencies import get_email_service, get_user_service
from app.models.activation_code import ActivationCode
from app.models.user import UserCreate
from app.services.email_service import EmailService
from app.services.user_service import UserService

router = APIRouter(prefix="/users/register")


@router.post("")
async def register_user(
    create_user: UserCreate,
    background_tasks: BackgroundTasks,
    user_service: UserService = Depends(get_user_service),
    email_service: EmailService = Depends(get_email_service),
) -> Response:
    activation_code: ActivationCode = await user_service.create(
        create_user.email,
        create_user.hash_password,
    )
    background_tasks.add_task(email_service.send_email, create_user.email, activation_code)
    return Response(status_code=status.HTTP_201_CREATED)
