from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, model_validator

class JobCreate(BaseModel):
    title: str = Field(min_length=2, max_length=180)
    description: str = Field(min_length=10)
    department_id: int | None = None
    location: str | None = None
    employment_type: str = "full_time"
    experience_level: str | None = None
    status: str = "draft"
    salary_min: int | None = Field(default=None, ge=0)
    salary_max: int | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def validate_salary(self):
        if self.salary_min is not None and self.salary_max is not None:
            if self.salary_min > self.salary_max:
                raise ValueError("Minimum maaş maksimum maaştan büyük olamaz.")
        if self.status not in {"draft", "published", "paused", "closed"}:
            raise ValueError("Geçersiz ilan durumu.")
        return self

class JobUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=180)
    description: str | None = Field(default=None, min_length=10)
    department_id: int | None = None
    location: str | None = None
    employment_type: str | None = None
    experience_level: str | None = None
    status: str | None = None
    salary_min: int | None = Field(default=None, ge=0)
    salary_max: int | None = Field(default=None, ge=0)

class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    company_id: int
    department_id: int | None
    created_by: int | None
    title: str
    description: str
    location: str | None
    employment_type: str
    experience_level: str | None
    status: str
    salary_min: int | None
    salary_max: int | None
    created_at: datetime
    updated_at: datetime | None
