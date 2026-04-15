from datetime import datetime, timedelta

from app.database import db


async def get_user_by_email(email: str) -> dict:
    db_pool = db.get_pool()
    async with db_pool.acquire() as connection:
        async with connection.transaction():
            user_query = """
                         SELECT *
                         FROM users
                         WHERE "email" = $1 \
                         """
            user_row: dict = await connection.fetchrow(user_query, email)
            return user_row


async def get_activation_code_by_user_id(user_id: str) -> dict:
    db_pool = db.get_pool()
    async with db_pool.acquire() as connection:
        async with connection.transaction():
            activation_code_query = """
                                    SELECT *
                                    FROM activation_codes
                                    WHERE "user_id" = $1 \
                                    """
            activation_code_row: dict = await connection.fetchrow(activation_code_query, user_id)
            return activation_code_row


async def force_code_expiration(activation_code_id: str, expiration_date: datetime) -> None:
    new_expiration_date = expiration_date - timedelta(minutes=2)
    db_pool = db.get_pool()
    async with db_pool.acquire() as connection:
        async with connection.transaction():
            # Update user to active
            update_code_query = """
                                UPDATE activation_codes \
                                SET activation_code_expires_at = $2 \
                                WHERE id = $1 \
                                """
            _ = await connection.fetchrow(
                update_code_query, activation_code_id, new_expiration_date
            )
