import uuid
from datetime import datetime, timezone
from unittest.mock import patch

import pytest
from app.models.activation_code import ActivationCode
from app.services.email_service import EmailService
from app.tasks.email_tasks import send_activation_email
from celery.exceptions import Retry


class TestEmailTasks:
    def test_send_activation_email_success(self) -> None:
        email = "test@example.com"
        activation_code_data = {
            "id": str(uuid.uuid4()),
            "user_id": str(uuid.uuid4()),
            "activation_code": 1234,
            "activation_code_expires_at": datetime.now(tz=timezone.utc).isoformat(),
            "created_at": datetime.now(tz=timezone.utc).isoformat(),
        }

        with patch.object(EmailService, "send_email") as mock_send_email:
            send_activation_email(email, activation_code_data)

        mock_send_email.assert_called_once_with(
            email, ActivationCode.model_validate(activation_code_data)
        )

    def test_ko_validation_error(self) -> None:
        email = "test@example.com"
        invalid_activation_code_data = {
            "id": "not-a-uuid",
            "user_id": str(uuid.uuid4()),
            "activation_code": "invalid",  # Should be an integer
            "activation_code_expires_at": "invalid-date",
            "created_at": datetime.now(tz=timezone.utc).isoformat(),
        }

        with patch.object(EmailService, "send_email") as mock_send_email:
            with pytest.raises(Exception) as exc_info:
                send_activation_email.apply(args=[email, invalid_activation_code_data], throw=True)

        assert isinstance(exc_info.value, Retry)
        mock_send_email.assert_not_called()
