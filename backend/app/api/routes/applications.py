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
from app.models.application_history import ApplicationHistory
from app.schemas.application import (
    ApplicationCreate,
    ApplicationStatusUpdate,
    ApplicationResponse,
    ApplicationHistoryResponse,
    APPLICATION_STATUSES,
)

router = APIRouter(prefix="/applications", tags=["Applications"])


def get_company_application(db: Session, application_id: int, company_id: int):
    return db.scalar(
        select(Application)
        .join(Job, Application.job_id == Job.id)
        .where(
            Application.id == application_id,
            Job.company_id == company_id,
        )
    )


@router.get("/", response_model=list[ApplicationResponse])
def list_applications(
    status: str | None = None,
    job_id: int | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = select(Application).join(Job).where(
        Job.company_id == user.company_id
    )

    if status:
        query = query.where(Application.status == status)

    if job_id:
        query = query.where(Application.job_id == job_id)

    return db.scalars(
        query.order_by(Application.applied_at.desc())
    ).all()


@router.post("/", response_model=ApplicationResponse, status_code=201)
def create_application(
    payload: ApplicationCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    candidate = db.scalar(
        select(Candidate).where(
            Candidate.id == payload.candidate_id,
            Candidate.company_id == user.company_id,
        )
    )

    job = db.scalar(
        select(Job).where(
            Job.id == payload.job_id,
            Job.company_id == user.company_id,
        )
    )

    if not candidate or not job:
        raise HTTPException(
            status_code=404,
            detail="Aday veya iş ilanı bulunamadı.",
        )

    if job.status != "published":
        raise HTTPException(
            status_code=400,
            detail="Yalnızca yayınlanmış ilanlara başvuru alınabilir.",
        )

    existing = db.scalar(
        select(Application).where(
            Application.candidate_id == candidate.id,
            Application.job_id == job.id,
        )
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Bu aday bu ilana zaten başvurmuş.",
        )

    application = Application(**payload.model_dump())
    db.add(application)
    db.flush()

    db.add(
        ApplicationHistory(
            application_id=application.id,
            changed_by=user.id,
            old_status=None,
            new_status=application.status,
            note="Başvuru oluşturuldu.",
        )
    )

    record_audit(
        db,
        user,
        "create",
        "application",
        application.id,
        {
            "candidate_id": candidate.id,
            "job_id": job.id,
        },
    )

    notify_company_members(
        db=db,
        actor=user,
        title="Yeni başvuru",
        message=f"{candidate.full_name}, {job.title} ilanına başvurdu.",
        notification_type="application",
        entity_type="application",
        entity_id=application.id,
    )

    db.commit()
    db.refresh(application)
    return application


@router.get("/{application_id}", response_model=ApplicationResponse)
def get_application(
    application_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    application = get_company_application(
        db, application_id, user.company_id
    )

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Başvuru bulunamadı.",
        )

    return application


@router.patch("/{application_id}/status", response_model=ApplicationResponse)
def update_application_status(
    application_id: int,
    payload: ApplicationStatusUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if payload.status not in APPLICATION_STATUSES:
        raise HTTPException(
            status_code=422,
            detail="Geçersiz başvuru durumu.",
        )

    application = get_company_application(
        db, application_id, user.company_id
    )

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Başvuru bulunamadı.",
        )

    old_status = application.status

    if old_status == payload.status:
        return application

    context = db.execute(
        select(Candidate.full_name, Job.title)
        .join(Application, Application.candidate_id == Candidate.id)
        .join(Job, Application.job_id == Job.id)
        .where(Application.id == application.id)
    ).one()

    application.status = payload.status

    db.add(
        ApplicationHistory(
            application_id=application.id,
            changed_by=user.id,
            old_status=old_status,
            new_status=payload.status,
            note=payload.note,
        )
    )

    record_audit(
        db,
        user,
        "status_change",
        "application",
        application.id,
        {
            "old_status": old_status,
            "new_status": payload.status,
        },
    )

    notify_company_members(
        db=db,
        actor=user,
        title="Başvuru durumu güncellendi",
        message=(
            f"{context.full_name} adlı adayın {context.title} "
            f"başvurusu {old_status} durumundan "
            f"{payload.status} durumuna geçti."
        ),
        notification_type="application_status",
        entity_type="application",
        entity_id=application.id,
    )

    db.commit()
    db.refresh(application)
    return application


@router.get(
    "/{application_id}/history",
    response_model=list[ApplicationHistoryResponse],
)
def application_history(
    application_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    application = get_company_application(
        db, application_id, user.company_id
    )

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Başvuru bulunamadı.",
        )

    return db.scalars(
        select(ApplicationHistory)
        .where(ApplicationHistory.application_id == application_id)
        .order_by(ApplicationHistory.changed_at.asc())
    ).all()
