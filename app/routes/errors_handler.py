import logging

from fastapi import FastAPI, Request, Response
from starlette import status
from starlette.responses import JSONResponse

from app.exceptions.exceptions import (
    ActivationCodeError,
    ObjNotFound,
    ProcessingError,
    UserAlreadyExists,
)

logger = logging.getLogger(__name__)


def add_all_errors_handlers(app: FastAPI) -> None:
    all_exception_handlers = [
        (UserAlreadyExists, _handle_user_already_exists_error),
        (ObjNotFound, _handle_obj_not_found_error),
        (ActivationCodeError, _handle_activation_code_expired_error),
        (ProcessingError, _handle_processing_error),
        (Exception, _handle_unhandled_exceptions),
    ]
    for custom_exception, custom_handler in all_exception_handlers:
        app.add_exception_handler(custom_exception, custom_handler)  # type: ignore


def _handle_user_already_exists_error(request: Request, exception: UserAlreadyExists) -> Response:
    logger.error(exception, exc_info=True)
    return JSONResponse(
        content={"error": f"A user already exists with this email: {exception.email}"},
        status_code=status.HTTP_400_BAD_REQUEST,
    )


def _handle_obj_not_found_error(request: Request, exception: ObjNotFound) -> Response:
    logger.error(exception, exc_info=True)
    return JSONResponse(
        content={"error": f"{exception.object_name} not found"},
        status_code=status.HTTP_404_NOT_FOUND,
    )


def _handle_activation_code_expired_error(
    request: Request, exception: ActivationCodeError
) -> Response:
    logger.error(exception, exc_info=True)
    return JSONResponse(
        content={"error": exception.args},
        status_code=status.HTTP_400_BAD_REQUEST,
    )


def _handle_processing_error(request: Request, exception: ProcessingError) -> Response:
    logger.error(exception, exc_info=True)
    return JSONResponse(
        content={"error": exception.args},
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )


def _handle_unhandled_exceptions(request: Request, exception: Exception) -> Response:
    logger.error(exception, exc_info=True)
    return JSONResponse(
        content={"error": "Internal error"},
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
