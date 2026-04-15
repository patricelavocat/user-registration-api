from fastapi import FastAPI

from app.routes import status, users


def add_app_routes(app: FastAPI) -> None:
    """Register routers to app."""
    app.include_router(status.router, tags=["Status"])
    app.include_router(users.router, tags=["Users"])
