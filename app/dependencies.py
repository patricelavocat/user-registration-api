from asyncpg import Pool
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pwdlib import PasswordHash
from starlette import status
from starlette.requests import Request

from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.services.email_service import EmailService
from app.services.user_service import UserService

security = HTTPBasic()


def get_db(request: Request) -> Pool:
    return request.app.state.db


def get_user_service(db: Pool = Depends(get_db)) -> UserService:
    repo = UserRepository(db)
    return UserService(repo)


def get_email_service() -> EmailService:
    return EmailService()


async def get_current_user(
    credentials: HTTPBasicCredentials = Depends(security),
    user_service: UserService = Depends(get_user_service),
) -> User:
    user = await user_service.get_user_by_email(credentials.username)

    if user:
        password_hash = PasswordHash.recommended()
        is_verified: bool = password_hash.verify(credentials.password, user.password_hash)

        if is_verified:
            return user

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid credentials",
        headers={"WWW-Authenticate": "Basic"},
    )
