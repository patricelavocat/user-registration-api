import base64
from datetime import datetime, timezone
from unittest.mock import patch

import freezegun
import pytest
from app.database import db
from app.exceptions.exceptions import ActivationCodeError, ProcessingError, UserAlreadyExists
from app.models.activation_code import ActivationCode
from app.models.user import UserCreate
from app.repositories.user_repository import UserRepository
from app.services.email_service import EmailService
from app.services.user_service import UserService
from httpx import AsyncClient
from starlette import status

from tests.test_utils import get_activation_code_by_user_id, get_user_by_email


@pytest.mark.asyncio
class TestRouterUsers:
    url = "users/register"

    async def test_ko_missing_email(self, client: AsyncClient) -> None:
        resp = await client.post(self.url, json={"password": "abcd"})
        assert resp.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
        assert resp.json() == {
            "detail": [
                {
                    "input": {"password": "abcd"},
                    "loc": ["body", "email"],
                    "msg": "Field required",
                    "type": "missing",
                }
            ]
        }

    async def test_ko_wrong_email_format(self, client: AsyncClient) -> None:
        resp = await client.post(self.url, json={"email": "wrong", "password": "abcd"})
        assert resp.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
        assert resp.json() == {
            "detail": [
                {
                    "ctx": {"reason": "An email address must have an @-sign."},
                    "input": "wrong",
                    "loc": ["body", "email"],
                    "msg": "value is not a valid email address: An email address must "
                    "have an @-sign.",
                    "type": "value_error",
                }
            ]
        }

    async def test_ko_missing_password(self, client: AsyncClient) -> None:
        resp = await client.post(self.url, json={"email": "email@example.com"})
        assert resp.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
        assert resp.json() == {
            "detail": [
                {
                    "input": {"email": "email@example.com"},
                    "loc": ["body", "password"],
                    "msg": "Field required",
                    "type": "missing",
                }
            ]
        }

    @freezegun.freeze_time("2026-02-10 14:00:00", tz_offset=0)
    async def test_ok(self, client: AsyncClient) -> None:
        email = "email@example.com"
        password = "abcd"

        # Add basic authentication
        credentials = base64.b64encode(f"{email}:{password}".encode()).decode()
        headers = {"Authorization": f"Basic {credentials}"}

        with patch.object(EmailService, "send_email", wraps=EmailService.send_email) as send_email:
            resp = await client.post(
                self.url, headers=headers, json={"email": email, "password": password}
            )
        assert resp.status_code == status.HTTP_201_CREATED

        user_in_db = await get_user_by_email(email)
        assert user_in_db["email"] == email
        assert user_in_db["is_active"] is False
        assert user_in_db["password_hash"].startswith("$argon2id$v=19$m=65536,t=3,p=4$")

        activation_code_in_db = await get_activation_code_by_user_id(user_in_db["id"])
        assert activation_code_in_db["user_id"] == user_in_db["id"]
        assert int(activation_code_in_db["activation_code"]) < 10000
        assert int(activation_code_in_db["activation_code"]) > 999
        assert activation_code_in_db["activation_code_expires_at"] == datetime(
            2026, 2, 10, 14, 1, tzinfo=timezone.utc
        )

        send_email.assert_called_once()

    async def test_ko_service_user_already_exists_error(self, client: AsyncClient) -> None:
        email = "email@example.com"
        password = "abcd"

        with patch.object(UserService, "create", side_effect=UserAlreadyExists(email)):
            resp = await client.post(self.url, json={"email": email, "password": password})

        assert resp.status_code == status.HTTP_400_BAD_REQUEST
        assert resp.json() == {"error": f"A user already exists with this email: {email}"}

    async def test_ko_service_processing_error(self, client: AsyncClient) -> None:
        email = "email@example.com"
        password = "abcd"

        with patch.object(UserService, "create", side_effect=ProcessingError("error in db")):
            resp = await client.post(self.url, json={"email": email, "password": password})

        assert resp.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert resp.json() == {"error": ["Processing error: error in db"]}

    async def test_ko_rate_limit(self, client: AsyncClient) -> None:
        email = "email@example.com"
        password = "abcd"
        with patch.object(UserService, "create", side_effect=ProcessingError("error in db")):
            for _ in range(20):
                resp = await client.post(self.url, json={"email": email, "password": password})
        assert resp.status_code == status.HTTP_429_TOO_MANY_REQUESTS


class TestConfirmRegistration:
    url = "users/register/confirm"

    async def _create_user(self) -> ActivationCode:
        user_create = UserCreate(email="user@example.com", password="abcdefgh")

        repository = UserRepository(db.get_pool())
        service = UserService(repository)
        activation_code = await service.create(
            email=user_create.email,
            password_hash=user_create.hash_password,
        )
        return activation_code

    async def test_ko_unauthenticated(self, client: AsyncClient) -> None:
        activation_code = await self._create_user()

        resp = await client.post(
            self.url, json={"activation_code": activation_code.activation_code}
        )
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED

    async def test_ok(self, client: AsyncClient) -> None:
        activation_code = await self._create_user()

        credentials = base64.b64encode(b"user@example.com:abcdefgh").decode()
        headers = {"Authorization": f"Basic {credentials}"}
        resp = await client.post(
            self.url, headers=headers, json={"activation_code": activation_code.activation_code}
        )
        assert resp.status_code == status.HTTP_200_OK

    async def test_ko_service_activation_code_error(self, client: AsyncClient) -> None:
        activation_code = await self._create_user()

        credentials = base64.b64encode(b"user@example.com:abcdefgh").decode()
        headers = {"Authorization": f"Basic {credentials}"}

        with patch.object(UserService, "confirm_registration", side_effect=ActivationCodeError()):
            resp = await client.post(
                self.url, headers=headers, json={"activation_code": activation_code.activation_code}
            )

        assert resp.status_code == status.HTTP_400_BAD_REQUEST
        assert resp.json() == {"error": ["Activation code wrong or expired"]}

    async def test_ko_service_processing_error(self, client: AsyncClient) -> None:
        activation_code = await self._create_user()

        credentials = base64.b64encode(b"user@example.com:abcdefgh").decode()
        headers = {"Authorization": f"Basic {credentials}"}

        with patch.object(
            UserService, "confirm_registration", side_effect=ProcessingError("error in db")
        ):
            resp = await client.post(
                self.url, headers=headers, json={"activation_code": activation_code.activation_code}
            )

        assert resp.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert resp.json() == {"error": ["Processing error: error in db"]}

    async def test_ko_rate_limit(self, client: AsyncClient) -> None:
        _ = await self._create_user()

        credentials = base64.b64encode(b"user@example.com:abcdefgh").decode()
        headers = {"Authorization": f"Basic {credentials}"}
        for _ in range(20):
            resp = await client.post(self.url, headers=headers, json={"activation_code": 1234})
        assert resp.status_code == status.HTTP_429_TOO_MANY_REQUESTS
