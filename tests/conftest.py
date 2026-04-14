import os
from pathlib import Path
from typing import AsyncGenerator

import pytest
from dotenv import load_dotenv

env_path = os.environ.get("ENV_PATH", ".env.example")
load_dotenv(dotenv_path=Path(__file__).parent.parent / env_path)

from app.database import db  # noqa


@pytest.fixture(scope="session")
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture(scope="function", autouse=True)
async def setup_database() -> AsyncGenerator[None, None]:
    """Initialize database connection pool for tests"""
    await db.connect()

    # Clean up database before each test
    pool = db.get_pool()
    async with pool.acquire() as connection:
        await connection.execute("TRUNCATE TABLE code_activations, users CASCADE")

    yield

    await db.disconnect()
