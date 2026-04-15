from asyncpg import Pool
from fastapi import Depends
from starlette.requests import Request

from app.repositories.user_repository import UserRepository
from app.services.email_service import EmailService
from app.services.user_service import UserService


def get_db(request: Request) -> Pool:
    return request.app.state.db


def get_user_service(db: Pool = Depends(get_db)) -> UserService:
    repo = UserRepository(db)
    return UserService(repo)


def get_email_service() -> EmailService:
    return EmailService()
