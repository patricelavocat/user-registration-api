from datetime import datetime

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class Status(BaseModel):
    """Schema for status API"""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    version: str | None = None
    start_date: datetime | None = None
