from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class ActivationCode(BaseModel):
    id: UUID
    user_id: UUID
    activation_code: int
    activation_code_expires_at: datetime
    created_at: datetime


class ActivationCodeConfirm(BaseModel):
    activation_code: int
