from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

APPLICATION_STATUSES = {
    "new", "screening", "interview", "assessment",
    "offer", "hired", "rejected"
}

class ApplicationCreate(BaseModel):
    candidate_id: int
    job_id: int
    source: str | None = None
    cover_letter: str | None = None

class ApplicationStatusUpdate(BaseModel):
    status: str
    note: str | None = None

class ApplicationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    candidate_id: int
    job_id: int
    status: str
    source: str | None
    cover_letter: str | None
    score: int | None
    applied_at: datetime
    updated_at: datetime | None

class ApplicationHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    application_id: int
    changed_by: int | None
    old_status: str | None
    new_status: str
    note: str | None
    changed_at: datetime
