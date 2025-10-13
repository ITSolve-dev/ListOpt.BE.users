from datetime import datetime

from pydantic import BaseModel, ConfigDict

from src.enums import CompanyStatus, Taxation


class Company(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    status: CompanyStatus
    taxation: Taxation | None = None
    min_order: int | None = None
    terms: str | None = None
    photo: str | None = None
    description: str | None = None
    user_id: int
    created_at: datetime
    updated_at: datetime | None = None
