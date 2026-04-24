from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, ConfigDict
from app.models.user import UserRole


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: str
    full_name: str
    role: UserRole
    org_id: UUID
    is_active: bool
    created_at: datetime


class UserRoleUpdate(BaseModel):
    role: UserRole


class ExportRequest(BaseModel):
    format: str  # "xlsx" | "pdf"
    period_year: int
    period_month: int
    category_ids: list[UUID] = []
