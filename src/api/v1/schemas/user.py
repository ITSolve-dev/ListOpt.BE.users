from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from src.enums import Country


class User(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        alias_generator=to_camel,
        validate_by_alias=True,
        populate_by_name=True,
    )
    id: int
    email: str
    password: str = Field(exclude=True)
    telephone: str
    is_active: bool
    role_id: int
    country: Country
    first_name: str
    last_name: str
    position: str
    created_at: datetime
    updated_at: datetime | None = None
