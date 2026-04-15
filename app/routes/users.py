from fastapi import APIRouter, BackgroundTasks, Depends
from starlette import status
from starlette.requests import Request
from starlette.responses import Response

from app import limiter
from app.dependencies import get_current_user, get_email_service, get_user_service
from app.models.activation_code import ActivationCode, ActivationCodeConfirm
from app.models.user import User, UserCreate
from app.services.email_service import EmailService
from app.services.user_service import UserService

router = APIRouter(prefix="/users/register")


@router.post("")
@limiter.limit("10/minute")
async def register_user(
    request: Request,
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


@router.post("/confirm")
@limiter.limit("1/minute")
async def confirm_user_registration(
    request: Request,
    activation_code_confirm: ActivationCodeConfirm,
    user_service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_user),
) -> Response:
    if not current_user.is_active:
        await user_service.confirm_registration(
            str(current_user.id), activation_code_confirm.activation_code
        )
    return Response(status_code=status.HTTP_200_OK)
