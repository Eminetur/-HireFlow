from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field


TEAM_ROLES = {"admin", "recruiter", "hiring_manager", "viewer"}


class TeamMemberCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    role: str = "recruiter"
    department_id: int | None = None


class TeamMemberUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=160)
    role: str | None = None
    department_id: int | None = None
    is_active: bool | None = None


class TeamMemberResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company_id: int
    department_id: int | None
    full_name: str
    email: EmailStr
    role: str
    is_active: bool
    created_at: datetime
