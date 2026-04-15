import os
from pathlib import Path
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from app.main import app
from asgi_lifespan import LifespanManager
from dotenv import load_dotenv
from httpx import ASGITransport, AsyncClient

env_path = os.environ.get("ENV_PATH", ".env.example")
load_dotenv(dotenv_path=Path(__file__).parent.parent / env_path)

from app import limiter  # noqa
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
        await connection.execute("TRUNCATE TABLE activation_codes, users CASCADE")

    # Reset rate limiter state before each test
    limiter.reset()

    yield

    await db.disconnect()


@pytest_asyncio.fixture
async def client() -> AsyncGenerator[AsyncClient]:
    async with LifespanManager(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            yield client
    app.dependency_overrides.clear()
