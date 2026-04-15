import uuid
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


class TestGetUserRepository:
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

        get_user = await repository.get_user_by_email(email)
        assert get_user == created_user

    async def test_not_found(self) -> None:
        email = "user@example.com"

        repository = UserRepository(db.get_pool())
        get_user = await repository.get_user_by_email(email)
        assert not get_user


class TestGetActivationCodeRepository:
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

        get_activation_code = await repository.get_activation_code_by_user_id(str(created_user.id))
        assert get_activation_code == created_activation_code

    async def test_not_found(self) -> None:
        user_id = uuid.uuid4()

        repository = UserRepository(db.get_pool())
        get_activation_code = await repository.get_activation_code_by_user_id(str(user_id))
        assert not get_activation_code


class TestActivateUserRepository:
    async def test_ok(self) -> None:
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

        get_user = await repository.get_user_by_email(email)
        assert get_user
        assert not get_user.is_active

        updated_user = await repository.activate_user(str(get_user.id))
        assert updated_user
        assert updated_user.is_active

    async def test_ok_already_active(self) -> None:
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

        get_user = await repository.get_user_by_email(email)
        assert get_user

        updated_user = await repository.activate_user(str(get_user.id))
        assert updated_user
        assert updated_user.is_active

        updated_user_2 = await repository.activate_user(str(get_user.id))
        assert updated_user_2
        assert updated_user_2.is_active

    async def test_ko_not_found(self) -> None:
        repository = UserRepository(db.get_pool())
        updated_user = await repository.activate_user(str(uuid.uuid4()))
        assert not updated_user
