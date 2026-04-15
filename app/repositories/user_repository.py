from datetime import datetime

from asyncpg import Pool

from app.models.activation_code import ActivationCode
from app.models.user import User


class UserRepository:
    def __init__(self, db_pool: Pool):
        self.db_pool = db_pool

    async def create(
        self,
        email: str,
        password_hash: str,
        activation_code: str,
        activation_code_expires_at: datetime,
    ) -> tuple[User, ActivationCode]:
        async with self.db_pool.acquire() as connection:
            async with connection.transaction():
                # Insert user
                user_query = """
                             INSERT INTO users (email, password_hash)
                             VALUES ($1, $2) RETURNING id, email, password_hash, is_active, created_at \
                             """
                user_row = await connection.fetchrow(user_query, email, password_hash)

                # Insert activation code
                activation_query = """
                                   INSERT INTO activation_codes (user_id, activation_code, activation_code_expires_at)
                                   VALUES ($1, $2, $3) RETURNING id, user_id, activation_code, activation_code_expires_at, created_at \
                                   """
                activation_code_raw = await connection.fetchrow(
                    activation_query, user_row["id"], activation_code, activation_code_expires_at
                )

        return self._user_from_row(row=user_row), self._activation_code_from_row(
            row=activation_code_raw
        )

    async def get_user_by_email(self, email: str) -> User | None:
        async with self.db_pool.acquire() as connection:
            async with connection.transaction():
                user_query = """
                             SELECT * \
                             FROM users \
                             WHERE "email" = $1 \
                             LIMIT 1 \
                             """
                user_row: dict = await connection.fetchrow(user_query, email)
                if not user_row:
                    return None
                return self._user_from_row(user_row)

    async def get_activation_code_by_user_id(self, user_id: str) -> ActivationCode | None:
        async with self.db_pool.acquire() as connection:
            async with connection.transaction():
                activation_code_query = """
                                            SELECT * \
                                            FROM activation_codes \
                                            WHERE "user_id" = $1 \
                                            LIMIT 1 \
                                            """
                activation_code_row: dict = await connection.fetchrow(
                    activation_code_query, user_id
                )
                if not activation_code_row:
                    return None
                return self._activation_code_from_row(activation_code_row)

    async def activate_user(self, user_id: str) -> User | None:
        async with self.db_pool.acquire() as connection:
            async with connection.transaction():
                # Update user to active
                update_user_query = """
                                    UPDATE users \
                                    SET is_active = TRUE \
                                    WHERE id = $1 \
                                    RETURNING id, email, password_hash, is_active, created_at \
                                    """
                user_row = await connection.fetchrow(update_user_query, user_id)

                if not user_row:
                    return None

                return self._user_from_row(user_row)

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
