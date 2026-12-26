from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, model_validator

class EvaluationCreate(BaseModel):
    application_id: int
    technical_score: int = Field(ge=0, le=100)
    communication_score: int = Field(ge=0, le=100)
    experience_score: int = Field(ge=0, le=100)
    culture_score: int = Field(ge=0, le=100)
    comments: str | None = None

    @model_validator(mode="after")
    def calculate_score(self):
        self.overall_score = round((
            self.technical_score + self.communication_score +
            self.experience_score + self.culture_score
        ) / 4)
        return self

    overall_score: int = 0

class EvaluationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    application_id: int
    evaluator_id: int
    technical_score: int
    communication_score: int
    experience_score: int
    culture_score: int
    overall_score: int
    comments: str | None
    created_at: datetime
