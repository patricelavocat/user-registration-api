import logging

from fastapi import FastAPI, Request, Response
from starlette import status
from starlette.responses import JSONResponse

from app.exceptions.exceptions import ProcessingError

logger = logging.getLogger(__name__)


def add_all_errors_handlers(app: FastAPI) -> None:
    all_exception_handlers = [
        (ProcessingError, _handle_processing_error),
        (Exception, _handle_unhandled_exceptions),
    ]
    for custom_exception, custom_handler in all_exception_handlers:
        app.add_exception_handler(custom_exception, custom_handler)  # type: ignore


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
