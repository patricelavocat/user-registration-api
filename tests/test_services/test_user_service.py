from datetime import datetime, timezone
from unittest.mock import ANY, MagicMock, patch

import freezegun
import pytest
from app.database import db
from app.exceptions.exceptions import ProcessingError
from app.repositories.user_repository import UserRepository
from app.services.user_service import UserService


class TestCreateUserService:
    @freezegun.freeze_time("2026-02-10 14:00:00", tz_offset=0)
    async def test_ok(self) -> None:
        email = "user@example.com"
        password_hash = "abcdefgh"

        repository = UserRepository(db)
        service = UserService(repository)

        with patch.object(
            UserRepository, "create", return_value=(MagicMock(), MagicMock())
        ) as mock_create:
            await service.create(
                email=email,
                password_hash=password_hash,
            )
        mock_create.assert_called_once_with(
            email, password_hash, ANY, datetime(2026, 2, 10, 14, 1, 0, tzinfo=timezone.utc)
        )

    # TODO: add tests email sent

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
