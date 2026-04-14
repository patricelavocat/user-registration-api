import asyncio
import sys
from pathlib import Path

import asyncpg

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.settings.config import settings  # noqa
from app.settings.logger_config import logger  # noqa


async def _create_migrations_table(conn: asyncpg.Connection) -> None:
    """Create the migrations tracking table if it doesn't exist"""
    await conn.execute(
        """
        CREATE TABLE IF NOT EXISTS migrations (
            id SERIAL PRIMARY KEY,
            name VARCHAR(255) NOT NULL UNIQUE,
            applied_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    logger.info("Migrations table ready")


async def _get_applied_migrations(conn: asyncpg.Connection) -> set[str]:
    """Get list of already applied migrations"""
    rows = await conn.fetch("SELECT name FROM migrations ORDER BY id")
    return {row["name"] for row in rows}


async def _apply_migration(conn: asyncpg.Connection, name: str, sql: str) -> None:
    """Apply a single migration"""
    async with conn.transaction():
        await conn.execute(sql)
        await conn.execute("INSERT INTO migrations (name) VALUES ($1)", name)
    logger.info(f"Applied migration: {name}")


async def _run_migrations() -> None:
    """Run all pending migrations"""
    # Connect to database
    conn = await asyncpg.connect(
        host=settings.POSTGRES.HOST,
        port=settings.POSTGRES.PORT,
        user=settings.POSTGRES.USER,
        password=settings.POSTGRES.PASSWORD,
        database=settings.POSTGRES.NAME,
    )

    try:
        await _create_migrations_table(conn)

        applied = await _get_applied_migrations(conn)

        migrations_dir = Path(__file__).parent / "versions"
        if not migrations_dir.exists():
            logger.warning(f"Migrations directory not found: {migrations_dir}")
            return

        migration_files = sorted(migrations_dir.glob("*.sql"))

        # Apply pending migrations
        for migration_file in migration_files:
            migration_name = migration_file.name

            if migration_name in applied:
                logger.info(f"Skipping already applied migration: {migration_name}")
                continue

            logger.info(f"Applying migration: {migration_name}")
            sql = migration_file.read_text()
            await _apply_migration(conn, migration_name, sql)

        logger.info("All migrations applied successfully")

    except Exception as e:
        logger.error(f"Migration failed: {e}")
        raise
    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(_run_migrations())
