import logging
import random
from datetime import datetime, timedelta, timezone

from asyncpg import UniqueViolationError

from app.exceptions.exceptions import ProcessingError, UserAlreadyExists
from app.models.activation_code import ActivationCode
from app.models.user import User
from app.repositories.user_repository import UserRepository

logger = logging.getLogger(__name__)


class UserService:
    def __init__(self, repository: UserRepository) -> None:
        self.repository = repository

    async def create(self, email: str, password_hash: str) -> ActivationCode:
        code = str(random.randint(1000, 9999))  # noqa
        activation_code_expired_at = datetime.now(tz=timezone.utc) + timedelta(minutes=1)
        try:
            _, activation_code = await self.repository.create(
                email, password_hash, code, activation_code_expired_at
            )
            return activation_code
        except UniqueViolationError:
            raise UserAlreadyExists(email)
        except Exception as exc:
            logger.error("Error while trying to create a user: %s", exc.args)
            raise ProcessingError(msg="Error while trying to create a user") from exc

    async def get_user_by_email(self, email: str) -> User:
        try:
            user = await self.repository.get_user_by_email(email)
            if not user:
                raise ProcessingError(msg="Error while trying to retrieve a user")
            return user
        except Exception as exc:
            logger.error("Error while trying to create a user: %s", exc.args)
            raise ProcessingError(msg="Error while trying to create a user") from exc
