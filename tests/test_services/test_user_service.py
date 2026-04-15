from datetime import datetime, timezone
from unittest.mock import patch

import freezegun
import pytest
from app.database import db
from app.exceptions.exceptions import ProcessingError, UserAlreadyExists
from app.repositories.user_repository import UserRepository
from app.services.user_service import UserService
from asyncpg import UniqueViolationError

from tests.test_utils import get_activation_code_by_user_id, get_user_by_email


class TestCreateUserService:
    @freezegun.freeze_time("2026-02-10 14:00:00", tz_offset=0)
    async def test_ok(self) -> None:
        email = "user@example.com"
        password_hash = "abcdefgh"

        repository = UserRepository(db.get_pool())
        service = UserService(repository)

        await service.create(
            email=email,
            password_hash=password_hash,
        )
        user_in_db = await get_user_by_email(email)
        assert user_in_db["email"] == email
        assert user_in_db["is_active"] is False
        assert user_in_db["password_hash"] == password_hash

        activation_code_in_db = await get_activation_code_by_user_id(user_in_db["id"])
        assert activation_code_in_db["user_id"] == user_in_db["id"]
        assert int(activation_code_in_db["activation_code"]) < 10000
        assert int(activation_code_in_db["activation_code"]) > 999
        assert activation_code_in_db["activation_code_expires_at"] == datetime(
            2026, 2, 10, 14, 1, tzinfo=timezone.utc
        )

    async def test_ko_user_already_exists(self) -> None:
        email = "user@example.com"
        password_hash = "abcdefgh"

        repository = UserRepository(db)
        service = UserService(repository)

        with patch.object(UserRepository, "create", side_effect=UniqueViolationError()):
            with pytest.raises(UserAlreadyExists) as exc_info:
                await service.create(
                    email=email,
                    password_hash=password_hash,
                )
        assert exc_info.value.email == email

    async def test_ko_repository_exception(self) -> None:
        email = "user@example.com"
        password_hash = "abcdefgh"

        repository = UserRepository(db)
        service = UserService(repository)

        with patch.object(UserRepository, "create", side_effect=Exception()):
            with pytest.raises(ProcessingError) as exc_info:
                await service.create(
                    email=email,
                    password_hash=password_hash,
                )
        assert exc_info.value.args == ("Processing error: Error while trying to create a user",)
