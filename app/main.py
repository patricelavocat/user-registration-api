from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

from app.settings.config import settings

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
)

Instrumentator().instrument(app).expose(app)
