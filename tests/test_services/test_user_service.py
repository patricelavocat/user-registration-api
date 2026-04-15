import uuid
from datetime import datetime, timezone
from unittest.mock import patch

import freezegun
import pytest
from app.database import db
from app.exceptions.exceptions import (
    ActivationCodeError,
    ObjNotFound,
    ProcessingError,
    UserAlreadyExists,
)
from app.repositories.user_repository import UserRepository
from app.services.user_service import UserService
from asyncpg import UniqueViolationError

from tests.test_utils import (
    force_code_expiration,
    get_activation_code_by_user_id,
    get_user_by_email,
)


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

        repository = UserRepository(db.get_pool())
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

        repository = UserRepository(db.get_pool())
        service = UserService(repository)

        with patch.object(UserRepository, "create", side_effect=Exception()):
            with pytest.raises(ProcessingError) as exc_info:
                await service.create(
                    email=email,
                    password_hash=password_hash,
                )
        assert exc_info.value.args == ("Processing error: Error while trying to create a user",)


class TestGetUserService:
    async def test_ok(self) -> None:
        email = "user@example.com"
        password_hash = "abcdefgh"

        repository = UserRepository(db.get_pool())
        service = UserService(repository)
        _ = await service.create(
            email=email,
            password_hash=password_hash,
        )

        get_user = await service.get_user_by_email(email)
        expected_user = await get_user_by_email(email)
        assert get_user == repository._user_from_row(expected_user)

    async def test_not_found(self) -> None:
        email = "user@example.com"

        repository = UserRepository(db.get_pool())
        service = UserService(repository)

        with pytest.raises(ObjNotFound) as exc_info:
            _ = await service.get_user_by_email(email)
        assert exc_info.value.object_name == "user"


class TestGetActivationCodeService:
    async def test_ok(self) -> None:
        email = "user@example.com"
        password_hash = "abcdefgh"

        repository = UserRepository(db.get_pool())
        service = UserService(repository)
        _ = await service.create(
            email=email,
            password_hash=password_hash,
        )
        expected_user = repository._user_from_row(await get_user_by_email(email))

        get_activation_code = await service.get_activation_code_by_user_id(str(expected_user.id))
        expected_activation_code = await get_activation_code_by_user_id(str(expected_user.id))
        assert get_activation_code == repository._activation_code_from_row(expected_activation_code)

    async def test_not_found(self) -> None:
        user_id = uuid.uuid4()

        repository = UserRepository(db.get_pool())
        service = UserService(repository)

        with pytest.raises(ObjNotFound) as exc_info:
            _ = await service.get_activation_code_by_user_id(str(user_id))
        assert exc_info.value.object_name == "activation_code"


class TestConfirmRegistration:
    async def test_ok(self) -> None:
        email = "user@example.com"
        password_hash = "abcdefgh"

        repository = UserRepository(db.get_pool())
        service = UserService(repository)
        activation_code = await service.create(
            email=email,
            password_hash=password_hash,
        )

        get_user = await service.get_user_by_email(email)
        assert not get_user.is_active

        await service.confirm_registration(str(get_user.id), activation_code.activation_code)
        updated_user = await service.get_user_by_email(email)
        assert updated_user.is_active

    async def test_ko_different_code(self) -> None:
        email = "user@example.com"
        password_hash = "abcdefgh"

        repository = UserRepository(db.get_pool())
        service = UserService(repository)
        _ = await service.create(
            email=email,
            password_hash=password_hash,
        )

        get_user = await service.get_user_by_email(email)
        assert not get_user.is_active

        with pytest.raises(ActivationCodeError) as exc_info:
            await service.confirm_registration(str(get_user.id), 1234)
        assert exc_info.value.args == ("Activation code wrong or expired",)

    async def test_ko_code_expired(self) -> None:
        email = "user@example.com"
        password_hash = "abcdefgh"

        repository = UserRepository(db.get_pool())
        service = UserService(repository)
        activation_code = await service.create(
            email=email,
            password_hash=password_hash,
        )
        assert activation_code

        get_user = await service.get_user_by_email(email)
        assert not get_user.is_active
        await force_code_expiration(
            str(activation_code.id), activation_code.activation_code_expires_at
        )

        with pytest.raises(ActivationCodeError) as exc_info:
            await service.confirm_registration(str(get_user.id), activation_code.activation_code)
        assert exc_info.value.args == ("Activation code wrong or expired",)

    async def test_ko_not_found(self) -> None:
        repository = UserRepository(db.get_pool())
        service = UserService(repository)
        with pytest.raises(ProcessingError) as exc_info:
            await service.confirm_registration(str(uuid.uuid4()), 1234)
        assert exc_info.value.args == ("Processing error: Error while trying to activate user",)
