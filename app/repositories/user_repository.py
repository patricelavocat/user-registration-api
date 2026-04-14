from datetime import datetime

from app.database import Database
from app.models.activation_code import ActivationCode
from app.models.user import User


class UserRepository:
    def __init__(self, db: Database):
        self.db = db

    async def create(
        self,
        email: str,
        password_hash: str,
        activation_code: str,
        activation_code_expires_at: datetime,
    ) -> tuple[User, ActivationCode]:
        pool = self.db.get_pool()
        async with pool.acquire() as connection:
            async with connection.transaction():
                # Insert user
                user_query = """
                             INSERT INTO users (email, password_hash)
                             VALUES ($1, $2) RETURNING id, email, password_hash, is_active, created_at \
                             """
                user_row = await connection.fetchrow(user_query, email, password_hash)

                # Insert activation code
                activation_query = """
                                   INSERT INTO code_activations (user_id, activation_code, activation_code_expires_at)
                                   VALUES ($1, $2, $3) RETURNING id, user_id, activation_code, activation_code_expires_at, created_at \
                                   """
                activation_code_raw = await connection.fetchrow(
                    activation_query, user_row["id"], activation_code, activation_code_expires_at
                )

        return self._user_from_row(row=user_row), self._activation_code_from_row(
            row=activation_code_raw
        )

    @staticmethod
    def _user_from_row(row: dict) -> User:
        return User(
            id=row["id"],
            email=row["email"],
            password_hash=row["password_hash"],
            is_active=row["is_active"],
            created_at=row["created_at"],
        )

    @staticmethod
    def _activation_code_from_row(row: dict) -> ActivationCode:
        return ActivationCode(
            id=row["id"],
            user_id=row["user_id"],
            activation_code=int(row["activation_code"]),
            activation_code_expires_at=row["activation_code_expires_at"],
            created_at=row["created_at"],
        )
