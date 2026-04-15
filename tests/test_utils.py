from app.database import db


async def get_user_by_email(email: str) -> dict:
    db_pool = db.get_pool()
    async with db_pool.acquire() as connection:
        async with connection.transaction():
            user_query = """
                                 SELECT * FROM users WHERE "email"=$1
                                 """
            user_row: dict = await connection.fetchrow(user_query, email)
            return user_row


async def get_activation_code_by_user_id(user_id: str) -> dict:
    db_pool = db.get_pool()
    async with db_pool.acquire() as connection:
        async with connection.transaction():
            activation_code_query = """
                                 SELECT * FROM activation_codes WHERE "user_id"=$1
                                 """
            activation_code_row: dict = await connection.fetchrow(activation_code_query, user_id)
            return activation_code_row
