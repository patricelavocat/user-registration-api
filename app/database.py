import asyncpg
from asyncpg import Pool

from app.settings.config import settings
from app.settings.logger_config import logger


class Database:
    """Database connection pool manager"""

    def __init__(self) -> None:
        self.pool: Pool | None = None

    async def connect(self) -> None:
        """Create database connection pool"""
        try:
            self.pool = await asyncpg.create_pool(
                host=settings.POSTGRES.HOST,
                port=settings.POSTGRES.PORT,
                user=settings.POSTGRES.USER,
                password=settings.POSTGRES.PASSWORD,
                database=settings.POSTGRES.NAME,
                min_size=settings.POSTGRES.POOL_MIN_SIZE,
                max_size=settings.POSTGRES.POOL_MAX_SIZE,
            )
            logger.info("Database connection pool created successfully")
        except Exception as e:
            logger.error(f"Failed to create database connection pool: {e}")
            raise

    async def disconnect(self) -> None:
        """Close database connection pool"""
        if self.pool:
            await self.pool.close()
            logger.info("Database connection pool closed")

    def get_pool(self) -> Pool:
        """Get the connection pool"""
        if not self.pool:
            raise RuntimeError("Database pool not initialized. Call connect() first.")
        return self.pool


# Global database instance
db = Database()
