from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from app.services.audit import record_audit
from app.models.user import User
from app.models.candidate import Candidate
from app.schemas.candidate import CandidateCreate, CandidateUpdate, CandidateResponse

router = APIRouter(prefix="/candidates", tags=["Candidates"])
UPLOAD_DIR = Path(__file__).resolve().parents[3] / "uploads" / "resumes"
MAX_FILE_SIZE = 10 * 1024 * 1024
ALLOWED_EXTENSIONS = {".pdf", ".docx"}

@router.get("/", response_model=list[CandidateResponse])
def list_candidates(
    search: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = select(Candidate).where(Candidate.company_id == user.company_id)
    if search:
        term = f"%{search.strip()}%"
        query = query.where(
            Candidate.full_name.ilike(term) | Candidate.email.ilike(term)
        )
    return db.scalars(query.order_by(Candidate.created_at.desc())).all()

@router.post("/", response_model=CandidateResponse, status_code=201)
def create_candidate(
    payload: CandidateCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    candidate_data = payload.model_dump()
    candidate_data["email"] = str(payload.email).lower()

    candidate = Candidate(
        **candidate_data,
        company_id=user.company_id,
    )
    db.add(candidate)
    try:
        db.flush()
        record_audit(db, user, "create", "candidate", candidate.id, {"full_name": candidate.full_name, "email": candidate.email})
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Bu aday bu şirkette zaten kayıtlı.")
    db.refresh(candidate)
    return candidate

@router.get("/{candidate_id}", response_model=CandidateResponse)
def get_candidate(
    candidate_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    candidate = db.scalar(select(Candidate).where(
        Candidate.id == candidate_id,
        Candidate.company_id == user.company_id,
    ))
    if not candidate:
        raise HTTPException(status_code=404, detail="Aday bulunamadı.")
    return candidate

@router.patch("/{candidate_id}", response_model=CandidateResponse)
def update_candidate(
    candidate_id: int,
    payload: CandidateUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    candidate = db.scalar(select(Candidate).where(
        Candidate.id == candidate_id,
        Candidate.company_id == user.company_id,
    ))
    if not candidate:
        raise HTTPException(status_code=404, detail="Aday bulunamadı.")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(candidate, key, str(value).lower() if key == "email" and value else value)
    record_audit(db, user, "update", "candidate", candidate.id, {"updated_fields": list(payload.model_dump(exclude_unset=True).keys())})
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Bu e-posta adresi zaten kayıtlı.")
    db.refresh(candidate)
    return candidate

@router.delete("/{candidate_id}", status_code=204)
def delete_candidate(
    candidate_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    candidate = db.scalar(select(Candidate).where(
        Candidate.id == candidate_id,
        Candidate.company_id == user.company_id,
    ))
    if not candidate:
        raise HTTPException(status_code=404, detail="Aday bulunamadı.")
    record_audit(db, user, "delete", "candidate", candidate.id, {"full_name": candidate.full_name})
    db.delete(candidate)
    db.commit()

@router.post("/{candidate_id}/resume", response_model=CandidateResponse)
async def upload_resume(
    candidate_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    candidate = db.scalar(select(Candidate).where(
        Candidate.id == candidate_id,
        Candidate.company_id == user.company_id,
    ))
    if not candidate:
        raise HTTPException(status_code=404, detail="Aday bulunamadı.")

    extension = Path(file.filename or "").suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=415, detail="Yalnızca PDF ve DOCX dosyaları kabul edilir.")

    content = await file.read(MAX_FILE_SIZE + 1)
    if not content:
        raise HTTPException(status_code=400, detail="Dosya boş.")
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="Dosya boyutu 10 MB sınırını aşıyor.")

    if extension == ".pdf" and not content.startswith(b"%PDF-"):
        raise HTTPException(status_code=400, detail="Geçerli bir PDF dosyası değil.")
    if extension == ".docx" and not content.startswith(b"PK"):
        raise HTTPException(status_code=400, detail="Geçerli bir DOCX dosyası değil.")

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid4().hex}{extension}"
    destination = UPLOAD_DIR / filename
    destination.write_bytes(content)

    old_path = candidate.resume_url
    candidate.resume_url = f"uploads/resumes/{filename}"
    record_audit(db, user, "upload_resume", "candidate", candidate.id, {"filename": filename})
    db.commit()
    db.refresh(candidate)

    if old_path:
        previous = Path(__file__).resolve().parents[3] / old_path
        if previous.parent == UPLOAD_DIR and previous.exists():
            previous.unlink()

    return candidate


@router.get("/{candidate_id}/resume")
def download_resume(
    candidate_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    candidate = db.scalar(select(Candidate).where(
        Candidate.id == candidate_id,
        Candidate.company_id == user.company_id,
    ))

    if not candidate:
        raise HTTPException(status_code=404, detail="Aday bulunamadı.")

    if not candidate.resume_url:
        raise HTTPException(status_code=404, detail="Adayın CV dosyası bulunamadı.")

    filename = Path(candidate.resume_url).name
    file_path = (UPLOAD_DIR / filename).resolve()

    if file_path.parent != UPLOAD_DIR.resolve() or not file_path.is_file():
        raise HTTPException(status_code=404, detail="CV dosyası bulunamadı.")

    extension = file_path.suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=404, detail="Geçersiz CV dosyası.")

    media_type = (
        "application/pdf"
        if extension == ".pdf"
        else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )

    return FileResponse(
        path=file_path,
        media_type=media_type,
        filename=f"candidate-resume{extension}",
    )
