from datetime import datetime
from uuid import UUID

from pwdlib import PasswordHash
from pydantic import BaseModel, EmailStr


class User(BaseModel):
    id: UUID
    email: EmailStr
    password_hash: str
    is_active: bool = False
    created_at: datetime


class UserCreate(BaseModel):
    email: EmailStr
    password: str

    @property
    def hash_password(self) -> str:
        password_hash = PasswordHash.recommended()
        hashed: str = password_hash.hash(self.password)
        return hashed
