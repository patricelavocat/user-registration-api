from fastapi import APIRouter, Depends
from starlette import status
from starlette.requests import Request
from starlette.responses import Response

from app import limiter
from app.dependencies import get_current_user, get_user_service
from app.models.activation_code import ActivationCode, ActivationCodeConfirm
from app.models.user import User, UserCreate
from app.routes.documentation.errors import (
    doc_error_400,
    doc_error_401,
    doc_error_404,
    doc_error_422,
    doc_error_429,
    doc_error_500,
)
from app.services.user_service import UserService
from app.tasks.email_tasks import send_activation_email

router = APIRouter(prefix="/users/register")


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="""
    Register a new user account with email and password.
    An activation code will be sent to the provided email address.
    The user must confirm their registration using this code.

    **Rate limit:** 10 requests per minute
    """,
    responses={
        201: {
            "description": "User successfully created and activation code sent",
        },
        **doc_error_400(
            "User already exists with this email",
            "A user already exists with this email: user@example.com",
        ),
        **doc_error_422("email", "value is not a valid email address"),
        **doc_error_429(),
        **doc_error_500(),
    },
)
@limiter.limit("10/minute")
async def register_user(
    request: Request,
    create_user: UserCreate,
    user_service: UserService = Depends(get_user_service),
) -> Response:
    activation_code: ActivationCode = await user_service.create(
        create_user.email,
        create_user.hash_password,
    )
    send_activation_email.apply_async(
        args=[create_user.email, activation_code.model_dump(mode="json")],
        task_id=f"email-{create_user.email}",
    )
    return Response(status_code=status.HTTP_201_CREATED)


@router.post(
    "/confirm",
    status_code=status.HTTP_200_OK,
    summary="Confirm user registration",
    description="""
    Confirm user registration using the activation code sent via email.
    Requires HTTP Basic Authentication with the user's email and password.
    The activation code must be valid and not expired.

    **Rate limit:** 1 request per minute
    """,
    responses={
        200: {
            "description": "User registration confirmed successfully",
        },
        **doc_error_400("Activation code wrong or expired", "Activation code wrong or expired"),
        **doc_error_401(),
        **doc_error_404("User or activation code not found", "User not found"),
        **doc_error_422("activation_code", "field required"),
        **doc_error_429(),
        **doc_error_500(),
    },
)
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
