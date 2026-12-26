from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class CandidateCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    email: EmailStr
    phone: str | None = None
    location: str | None = None
    headline: str | None = None
    linkedin_url: str | None = None
    portfolio_url: str | None = None
    notes: str | None = None

class CandidateUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=160)
    email: EmailStr | None = None
    phone: str | None = None
    location: str | None = None
    headline: str | None = None
    linkedin_url: str | None = None
    portfolio_url: str | None = None
    notes: str | None = None

class CandidateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    company_id: int
    full_name: str
    email: EmailStr
    phone: str | None
    location: str | None
    headline: str | None
    resume_url: str | None
    linkedin_url: str | None
    portfolio_url: str | None
    notes: str | None
    created_at: datetime
