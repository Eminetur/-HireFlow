from collections import Counter
from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.job import Job
from app.models.application import Application

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/applications")
def application_report(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    applications = db.scalars(
        select(Application)
        .join(Job)
        .where(Job.company_id == user.company_id)
    ).all()

    statuses = Counter(item.status for item in applications)
    total = len(applications)
    hired = statuses.get("hired", 0)
    rejected = statuses.get("rejected", 0)

    monthly = Counter()
    for item in applications:
        if item.applied_at:
            monthly[item.applied_at.strftime("%Y-%m")] += 1

    return {
        "total_applications": total,
        "hired": hired,
        "rejected": rejected,
        "hiring_rate": round(hired / total * 100, 2) if total else 0,
        "status_distribution": [
            {"status": status, "count": count}
            for status, count in sorted(statuses.items())
        ],
        "monthly_applications": [
            {"month": month, "count": count}
            for month, count in sorted(monthly.items())
        ],
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }


@router.get("/jobs")
def job_report(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    jobs = db.scalars(
        select(Job).where(Job.company_id == user.company_id)
    ).all()

    statuses = Counter(job.status for job in jobs)

    return {
        "total_jobs": len(jobs),
        "status_distribution": [
            {"status": status, "count": count}
            for status, count in sorted(statuses.items())
        ],
    }
