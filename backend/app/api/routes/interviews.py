from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_user
from app.services.audit import record_audit
from app.services.notifications import notify_company_members
from app.models.user import User
from app.models.job import Job
from app.models.candidate import Candidate
from app.models.application import Application
from app.models.interview import Interview
from app.schemas.interview import (
    InterviewCreate,
    InterviewUpdate,
    InterviewResponse,
)

router = APIRouter(prefix="/interviews", tags=["Interviews"])


def get_interview(db: Session, interview_id: int, company_id: int):
    return db.scalar(
        select(Interview)
        .join(Application, Interview.application_id == Application.id)
        .join(Job, Application.job_id == Job.id)
        .where(
            Interview.id == interview_id,
            Job.company_id == company_id,
        )
    )


def get_interview_context(db: Session, application_id: int):
    return db.execute(
        select(Candidate.full_name, Job.title)
        .join(Application, Application.candidate_id == Candidate.id)
        .join(Job, Application.job_id == Job.id)
        .where(Application.id == application_id)
    ).one()


@router.get("/", response_model=list[InterviewResponse])
def list_interviews(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return db.scalars(
        select(Interview)
        .join(Application)
        .join(Job)
        .where(Job.company_id == user.company_id)
        .order_by(Interview.scheduled_at)
    ).all()


@router.post("/", response_model=InterviewResponse, status_code=201)
def create_interview(
    payload: InterviewCreate,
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
        raise HTTPException(
            status_code=404,
            detail="Başvuru bulunamadı.",
        )

    context = get_interview_context(db, application.id)

    interview = Interview(
        **payload.model_dump(),
        interviewer_id=user.id,
    )

    db.add(interview)
    db.flush()

    record_audit(
        db,
        user,
        "create",
        "interview",
        interview.id,
        {"application_id": interview.application_id},
    )

    notify_company_members(
        db=db,
        actor=user,
        title="Yeni mülakat planlandı",
        message=(
            f"{context.full_name} adlı aday için "
            f"{context.title} pozisyonunda mülakat planlandı. "
            f"Tarih: {interview.scheduled_at}"
        ),
        notification_type="interview",
        entity_type="interview",
        entity_id=interview.id,
    )

    db.commit()
    db.refresh(interview)
    return interview


@router.patch("/{interview_id}", response_model=InterviewResponse)
def update_interview(
    interview_id: int,
    payload: InterviewUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    interview = get_interview(
        db, interview_id, user.company_id
    )

    if not interview:
        raise HTTPException(
            status_code=404,
            detail="Mülakat bulunamadı.",
        )

    changes = payload.model_dump(exclude_unset=True)

    if changes.get("status") is not None and changes["status"] not in {
        "scheduled",
        "completed",
        "cancelled",
        "no_show",
    }:
        raise HTTPException(
            status_code=422,
            detail="Geçersiz mülakat durumu.",
        )

    if not changes:
        return interview

    context = get_interview_context(
        db, interview.application_id
    )

    for key, value in changes.items():
        setattr(interview, key, value)

    record_audit(
        db,
        user,
        "update",
        "interview",
        interview.id,
        {"updated_fields": list(changes.keys())},
    )

    notify_company_members(
        db=db,
        actor=user,
        title="Mülakat güncellendi",
        message=(
            f"{context.full_name} adlı adayın "
            f"{context.title} pozisyonundaki mülakatı güncellendi. "
            f"Değişen alanlar: {', '.join(changes.keys())}"
        ),
        notification_type="interview_update",
        entity_type="interview",
        entity_id=interview.id,
    )

    db.commit()
    db.refresh(interview)
    return interview


@router.delete("/{interview_id}", status_code=204)
def delete_interview(
    interview_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    interview = get_interview(
        db, interview_id, user.company_id
    )

    if not interview:
        raise HTTPException(
            status_code=404,
            detail="Mülakat bulunamadı.",
        )

    record_audit(
        db,
        user,
        "delete",
        "interview",
        interview.id,
    )

    db.delete(interview)
    db.commit()
