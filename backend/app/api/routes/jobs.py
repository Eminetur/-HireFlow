from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from app.services.audit import record_audit
from app.models.user import User
from app.models.job import Job
from app.models.department import Department
from app.schemas.job import JobCreate, JobUpdate, JobResponse

router = APIRouter(prefix="/jobs", tags=["Jobs"])

def validate_department(db: Session, department_id: int | None, company_id: int):
    if department_id is None:
        return
    department = db.scalar(
        select(Department).where(
            Department.id == department_id,
            Department.company_id == company_id,
        )
    )
    if not department:
        raise HTTPException(status_code=400, detail="Seçilen departman bulunamadı.")

@router.get("/", response_model=list[JobResponse])
def list_jobs(
    status: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = select(Job).where(Job.company_id == user.company_id)
    if status:
        query = query.where(Job.status == status)
    return db.scalars(query.order_by(Job.created_at.desc())).all()

@router.post("/", response_model=JobResponse, status_code=201)
def create_job(
    payload: JobCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    validate_department(db, payload.department_id, user.company_id)
    job = Job(
        **payload.model_dump(),
        company_id=user.company_id,
        created_by=user.id,
    )
    db.add(job)
    db.flush()
    record_audit(db, user, "create", "job", job.id, {"title": job.title})
    db.commit()
    db.refresh(job)
    return job

@router.get("/{job_id}", response_model=JobResponse)
def get_job(
    job_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    job = db.scalar(
        select(Job).where(Job.id == job_id, Job.company_id == user.company_id)
    )
    if not job:
        raise HTTPException(status_code=404, detail="İş ilanı bulunamadı.")
    return job

@router.patch("/{job_id}", response_model=JobResponse)
def update_job(
    job_id: int,
    payload: JobUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    job = db.scalar(
        select(Job).where(Job.id == job_id, Job.company_id == user.company_id)
    )
    if not job:
        raise HTTPException(status_code=404, detail="İş ilanı bulunamadı.")

    changes = payload.model_dump(exclude_unset=True)
    if "department_id" in changes:
        validate_department(db, changes["department_id"], user.company_id)
    if changes.get("status") is not None and changes["status"] not in {
        "draft", "published", "paused", "closed"
    }:
        raise HTTPException(status_code=422, detail="Geçersiz ilan durumu.")

    for key, value in changes.items():
        setattr(job, key, value.strip() if key == "title" and value else value)

    if job.salary_min is not None and job.salary_max is not None:
        if job.salary_min > job.salary_max:
            raise HTTPException(status_code=422, detail="Minimum maaş maksimum maaştan büyük olamaz.")

    record_audit(db, user, "update", "job", job.id, {"updated_fields": list(changes.keys())})
    db.commit()
    db.refresh(job)
    return job

@router.delete("/{job_id}", status_code=204)
def delete_job(
    job_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    job = db.scalar(
        select(Job).where(Job.id == job_id, Job.company_id == user.company_id)
    )
    if not job:
        raise HTTPException(status_code=404, detail="İş ilanı bulunamadı.")
    record_audit(db, user, "delete", "job", job.id, {"title": job.title})
    db.delete(job)
    db.commit()
    return Response(status_code=204)
