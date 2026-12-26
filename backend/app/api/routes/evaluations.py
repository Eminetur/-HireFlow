from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from app.services.audit import record_audit
from app.models.user import User
from app.models.job import Job
from app.models.application import Application
from app.models.evaluation import Evaluation
from app.schemas.evaluation import EvaluationCreate, EvaluationResponse

router = APIRouter(prefix="/evaluations", tags=["Evaluations"])

@router.get("/", response_model=list[EvaluationResponse])
def list_evaluations(
    application_id: int | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = (
        select(Evaluation)
        .join(Application)
        .join(Job)
        .where(Job.company_id == user.company_id)
    )
    if application_id:
        query = query.where(Evaluation.application_id == application_id)
    return db.scalars(query.order_by(Evaluation.created_at.desc())).all()

@router.post("/", response_model=EvaluationResponse, status_code=201)
def create_evaluation(
    payload: EvaluationCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    application = db.scalar(
        select(Application)
        .join(Job)
        .where(
            Application.id == payload.application_id,
            Job.company_id == user.company_id,
        )
    )
    if not application:
        raise HTTPException(status_code=404, detail="Başvuru bulunamadı.")
    evaluation = Evaluation(
        **payload.model_dump(),
        evaluator_id=user.id,
    )
    db.add(evaluation)
    db.flush()
    application.score = payload.overall_score
    record_audit(db, user, "create", "evaluation", evaluation.id, {"application_id": application.id, "overall_score": payload.overall_score})
    db.commit()
    db.refresh(evaluation)
    return evaluation
