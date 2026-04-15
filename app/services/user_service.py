import logging
import random
from datetime import datetime, timedelta, timezone

from asyncpg import UniqueViolationError

from app.exceptions.exceptions import (
    ActivationCodeError,
    ObjNotFound,
    ProcessingError,
    UserAlreadyExists,
)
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
        except Exception as exc:
            logger.error("Error while trying to get a user: %s", exc.args)
            raise ProcessingError(msg="Error while trying to get a user by email") from exc

        if not user:
            raise ObjNotFound("user")
        return user

    async def get_activation_code_by_user_id(self, user_id: str) -> ActivationCode:
        try:
            activation_code = await self.repository.get_activation_code_by_user_id(user_id)
        except Exception as exc:
            logger.error("Error while trying to get an activation_code: %s", exc.args)
            raise ProcessingError(
                msg="Error while trying to get an activation_code by user_id"
            ) from exc

        if not activation_code:
            raise ObjNotFound("activation_code")
        return activation_code

    async def confirm_registration(self, user_id: str, code: int) -> None:
        now = datetime.now(tz=timezone.utc)
        try:
            activation_code = await self.get_activation_code_by_user_id(user_id)
        except Exception as exc:
            logger.error("Error while trying to activate user: %s", exc.args)
            raise ProcessingError(msg="Error while trying to activate user") from exc

        if (
            now - timedelta(minutes=1) > activation_code.activation_code_expires_at
            or activation_code.activation_code != code
        ):
            raise ActivationCodeError()

        await self.repository.activate_user(user_id)
