import logging
from typing import Any

from app.celery_app import celery_app
from app.models.activation_code import ActivationCode
from app.services.email_service import EmailService

logger = logging.getLogger(__name__)


@celery_app.task(name="send_activation_email", bind=True, max_retries=3)
def send_activation_email(self: Any, email: str, activation_code_data: dict) -> None:
    try:
        activation_code = ActivationCode.model_validate(activation_code_data)

        email_service = EmailService()
        email_service.send_email(email, activation_code)

        logger.info(f"Activation email sent successfully to {email}")
    except Exception as exc:
        logger.error(f"Failed to send activation email to {email}: {exc}")
        # Retry with exponential backoff
        raise self.retry(exc=exc, countdown=2**self.request.retries)
