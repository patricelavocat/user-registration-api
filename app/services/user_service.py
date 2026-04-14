import random
from datetime import datetime, timedelta, timezone

from app.repositories.user_repository import UserRepository


class UserService:
    def __init__(self, repository: UserRepository) -> None:
        self.repository = repository

    async def create(self, email: str, password_hash: str) -> None:
        code = str(random.randint(1000, 9999))  # noqa
        activation_code_expired_at = datetime.now(tz=timezone.utc) + timedelta(minutes=1)
        _, _ = await self.repository.create(email, password_hash, code, activation_code_expired_at)

        # TODO: send email with activation code
