from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from app.core.security import Role


class WorkspaceCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    organization_id: UUID | None = None
    organization_name: str | None = Field(default=None, min_length=2, max_length=160)

    @field_validator("name", "organization_name")
    @classmethod
    def strip_and_validate(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        if len(stripped) < 2:
            raise ValueError("Value is too short.")
        return stripped


class WorkspaceRead(BaseModel):
    id: UUID
    organization_id: UUID
    name: str
    slug: str
    role: Role
    created_at: datetime


class WorkspaceListResponse(BaseModel):
    items: list[WorkspaceRead]
    total: int
    limit: int
    offset: int


class MemberRead(BaseModel):
    id: UUID
    user_id: str
    email: str | None
    display_name: str | None
    role: Role
    created_at: datetime


class MemberListResponse(BaseModel):
    items: list[MemberRead]
    total: int
    limit: int
    offset: int


class MemberRoleUpdate(BaseModel):
    role: Role
