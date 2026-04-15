import uuid
from datetime import datetime, timezone
from unittest.mock import patch

from app.models.activation_code import ActivationCode
from app.services.email_service import EmailService
from app.settings.config import settings


class TestEmailService:
    def test_send_email(self) -> None:
        email = "abcd@example.com"
        activation_code = ActivationCode(
            id=uuid.uuid4(),
            user_id=uuid.uuid4(),
            activation_code=1234,
            activation_code_expires_at=datetime.now(tz=timezone.utc),
            created_at=datetime.now(tz=timezone.utc),
        )
        service = EmailService()
        with patch.object(EmailService, "_send_email") as send_email:
            service.send_email(email, activation_code)
        send_email.assert_called_once()

        message = send_email.call_args[0][0]
        assert message["subject"] == "Activation Code"
        assert message["to"] == email
        assert message["from"] == "noreply@example.com"
        assert (
            message.get_payload()
            == f"""Please activate your account by clicking on the link below: it will expire in 1 minute.
Activation Code link: {settings.EXTERNAL_URL}/users/registration/confirm/{activation_code.id}?code=1234"""
        )
