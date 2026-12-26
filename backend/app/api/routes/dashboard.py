from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.job import Job
from app.models.candidate import Candidate
from app.models.application import Application
from app.models.interview import Interview

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats")
def dashboard_stats(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    company_id = user.company_id

    total_jobs = db.scalar(
        select(func.count(Job.id)).where(Job.company_id == company_id)
    ) or 0

    active_jobs = db.scalar(
        select(func.count(Job.id)).where(
            Job.company_id == company_id,
            Job.status == "published",
        )
    ) or 0

    total_candidates = db.scalar(
        select(func.count(Candidate.id)).where(
            Candidate.company_id == company_id
        )
    ) or 0

    application_query = (
        select(func.count(Application.id))
        .join(Job)
        .where(Job.company_id == company_id)
    )
    total_applications = db.scalar(application_query) or 0

    hired = db.scalar(
        select(func.count(Application.id))
        .join(Job)
        .where(
            Job.company_id == company_id,
            Application.status == "hired",
        )
    ) or 0

    pending = db.scalar(
        select(func.count(Application.id))
        .join(Job)
        .where(
            Job.company_id == company_id,
            Application.status.in_(["new", "screening"]),
        )
    ) or 0

    upcoming_interviews = db.scalar(
        select(func.count(Interview.id))
        .join(Application)
        .join(Job)
        .where(
            Job.company_id == company_id,
            Interview.status == "scheduled",
        )
    ) or 0

    return {
        "total_jobs": total_jobs,
        "active_jobs": active_jobs,
        "total_candidates": total_candidates,
        "total_applications": total_applications,
        "hired_candidates": hired,
        "pending_applications": pending,
        "upcoming_interviews": upcoming_interviews,
    }
