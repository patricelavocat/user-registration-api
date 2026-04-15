from contextlib import asynccontextmanager

from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator
from slowapi.middleware import SlowAPIASGIMiddleware

from app import limiter
from app.database import db
from app.routes import add_app_routes
from app.routes.errors_handler import add_all_errors_handlers
from app.settings.config import settings
from app.settings.logger_config import logger


@asynccontextmanager
async def lifespan(app: FastAPI):  # type: ignore
    logger.info("Starting up application...")
    await db.connect()
    logger.info("Database connection pool initialized")
    app.state.db = db.get_pool()
    yield

    logger.info("Shutting down application...")
    await db.disconnect()
    logger.info("Database connection pool closed")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    lifespan=lifespan,
)
app.state.limiter = limiter

app.add_middleware(SlowAPIASGIMiddleware)

add_app_routes(app)
add_all_errors_handlers(app)

Instrumentator().instrument(app).expose(app)
