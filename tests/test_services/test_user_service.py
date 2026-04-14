from unittest.mock import MagicMock, patch

from app.database import db
from app.repositories.user_repository import UserRepository
from app.services.user_service import UserService


class TestCreateUserService:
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
        mock_create.assert_called_once()

    # TODO: add tests email sent
