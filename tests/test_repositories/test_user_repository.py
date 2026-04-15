from datetime import datetime, timezone

import pytest
from app.database import db
from app.repositories.user_repository import UserRepository
from asyncpg import StringDataRightTruncationError, UniqueViolationError


class TestCreateUserRepository:
    async def test_ok(self) -> None:
        email = "user@example.com"
        password_hash = "abcdefgh"
        activation_code = "1234"
        activation_code_expires_at = datetime.now(tz=timezone.utc)

        repository = UserRepository(db.get_pool())
        created_user, created_activation_code = await repository.create(
            email=email,
            password_hash=password_hash,
            activation_code=activation_code,
            activation_code_expires_at=activation_code_expires_at,
        )
        assert created_user.id
        assert created_user.created_at
        assert created_user.email == email
        assert created_user.password_hash == password_hash
        assert not created_user.is_active

        assert created_activation_code.id
        assert created_activation_code.created_at
        assert created_activation_code.activation_code == int(activation_code)
        assert created_activation_code.activation_code_expires_at == activation_code_expires_at

    async def test_ko_already_exists(self) -> None:
        email = "user@example.com"
        password_hash = "abcdefgh"
        activation_code = "1234"
        activation_code_expires_at = datetime.now(tz=timezone.utc)

        repository = UserRepository(db.get_pool())
        _, _ = await repository.create(
            email=email,
            password_hash=password_hash,
            activation_code=activation_code,
            activation_code_expires_at=activation_code_expires_at,
        )

        with pytest.raises(UniqueViolationError) as exc_info:
            _, _ = await repository.create(
                email=email,
                password_hash=password_hash,
                activation_code=activation_code,
                activation_code_expires_at=activation_code_expires_at,
            )
        assert (
            str(exc_info.value.message)
            == 'duplicate key value violates unique constraint "users_email_key"'
        )

    async def test_ko_wrong_activation_code(self) -> None:
        email = "user@example.com"
        password_hash = "abcdefgh"
        activation_code = "12345678"
        activation_code_expires_at = datetime.now(tz=timezone.utc)

        repository = UserRepository(db.get_pool())

        with pytest.raises(StringDataRightTruncationError) as exc_info:
            _, _ = await repository.create(
                email=email,
                password_hash=password_hash,
                activation_code=activation_code,
                activation_code_expires_at=activation_code_expires_at,
            )
        assert str(exc_info.value.message) == "value too long for type character varying(4)"
