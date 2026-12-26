from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class InterviewCreate(BaseModel):
    application_id: int
    scheduled_at: datetime
    duration_minutes: int = Field(default=60, ge=15, le=480)
    interview_type: str = "technical"
    location: str | None = None
    meeting_url: str | None = None

class InterviewUpdate(BaseModel):
    scheduled_at: datetime | None = None
    duration_minutes: int | None = Field(default=None, ge=15, le=480)
    interview_type: str | None = None
    location: str | None = None
    meeting_url: str | None = None
    status: str | None = None
    feedback: str | None = None

class InterviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    application_id: int
    interviewer_id: int | None
    scheduled_at: datetime
    duration_minutes: int
    interview_type: str
    location: str | None
    meeting_url: str | None
    status: str
    feedback: str | None
