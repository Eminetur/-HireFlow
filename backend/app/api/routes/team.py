import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_user, require_roles
from app.core.security import hash_password
from app.models.user import User
from app.models.department import Department
from app.models.audit_log import AuditLog
from app.schemas.team import (
    TeamMemberCreate,
    TeamMemberUpdate,
    TeamMemberResponse,
    TEAM_ROLES,
)

router = APIRouter(prefix="/team", tags=["Team"])


def write_audit(db, user, action, entity_type, entity_id, details=None):
    db.add(AuditLog(
        company_id=user.company_id,
        actor_id=user.id,
        action=action,
        entity_type=entity_type,
        entity_id=str(entity_id) if entity_id is not None else None,
        details=json.dumps(details, ensure_ascii=False) if details else None,
    ))


def validate_department(db, department_id, company_id):
    if department_id is None:
        return

    department = db.scalar(
        select(Department).where(
            Department.id == department_id,
            Department.company_id == company_id,
        )
    )

    if not department:
        raise HTTPException(
            status_code=400,
            detail="Departman bulunamadı.",
        )


@router.get("/", response_model=list[TeamMemberResponse])
def list_team(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return db.scalars(
        select(User)
        .where(User.company_id == user.company_id)
        .order_by(User.created_at.desc())
    ).all()


@router.post("/", response_model=TeamMemberResponse, status_code=201)
def create_team_member(
    payload: TeamMemberCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("admin")),
):
    email = str(payload.email).lower()

    if payload.role not in TEAM_ROLES:
        raise HTTPException(status_code=422, detail="Geçersiz kullanıcı rolü.")

    existing = db.scalar(select(User).where(User.email == email))
    if existing:
        raise HTTPException(status_code=409, detail="Bu e-posta zaten kayıtlı.")

    validate_department(db, payload.department_id, user.company_id)

    member = User(
        company_id=user.company_id,
        department_id=payload.department_id,
        full_name=payload.full_name.strip(),
        email=email,
        password_hash=hash_password(payload.password),
        role=payload.role,
        is_active=True,
    )

    db.add(member)
    db.flush()

    write_audit(
        db, user, "create", "team_member", member.id,
        {"email": email, "role": payload.role},
    )

    db.commit()
    db.refresh(member)
    return member


@router.patch("/{member_id}", response_model=TeamMemberResponse)
def update_team_member(
    member_id: int,
    payload: TeamMemberUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("admin")),
):
    member = db.scalar(
        select(User).where(
            User.id == member_id,
            User.company_id == user.company_id,
        )
    )

    if not member:
        raise HTTPException(status_code=404, detail="Ekip üyesi bulunamadı.")

    changes = payload.model_dump(exclude_unset=True)

    if member.id == user.id and changes.get("is_active") is False:
        raise HTTPException(
            status_code=400,
            detail="Kendi hesabınızı devre dışı bırakamazsınız.",
        )

    if member.id == user.id and changes.get("role") != "admin" and "role" in changes:
        raise HTTPException(
            status_code=400,
            detail="Kendi admin rolünüzü değiştiremezsiniz.",
        )

    if "role" in changes and changes["role"] not in TEAM_ROLES:
        raise HTTPException(status_code=422, detail="Geçersiz kullanıcı rolü.")

    if "department_id" in changes:
        validate_department(db, changes["department_id"], user.company_id)

    if member.role == "admin" and (
        changes.get("role") not in (None, "admin")
        or changes.get("is_active") is False
    ):
        other_admin = db.scalar(
            select(User).where(
                User.company_id == user.company_id,
                User.role == "admin",
                User.is_active.is_(True),
                User.id != member.id,
            )
        )
        if not other_admin:
            raise HTTPException(
                status_code=400,
                detail="Şirketin son aktif admin hesabı değiştirilemez.",
            )

    before = {
        key: getattr(member, key)
        for key in changes
    }

    for key, value in changes.items():
        setattr(member, key, value.strip() if key == "full_name" and value else value)

    write_audit(
        db, user, "update", "team_member", member.id,
        {"before": before, "after": changes},
    )

    db.commit()
    db.refresh(member)
    return member
