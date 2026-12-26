from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.department import Department
from app.schemas.department import DepartmentCreate, DepartmentUpdate, DepartmentResponse

router = APIRouter(prefix="/departments", tags=["Departments"])

@router.get("/", response_model=list[DepartmentResponse])
def list_departments(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return db.scalars(
        select(Department)
        .where(Department.company_id == user.company_id)
        .order_by(Department.name)
    ).all()

@router.post("/", response_model=DepartmentResponse, status_code=201)
def create_department(
    payload: DepartmentCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    department = Department(
        company_id=user.company_id,
        name=payload.name.strip(),
        description=payload.description,
    )
    db.add(department)
    db.commit()
    db.refresh(department)
    return department

@router.get("/{department_id}", response_model=DepartmentResponse)
def get_department(
    department_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    department = db.scalar(
        select(Department).where(
            Department.id == department_id,
            Department.company_id == user.company_id,
        )
    )
    if not department:
        raise HTTPException(status_code=404, detail="Departman bulunamadı.")
    return department

@router.patch("/{department_id}", response_model=DepartmentResponse)
def update_department(
    department_id: int,
    payload: DepartmentUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    department = db.scalar(
        select(Department).where(
            Department.id == department_id,
            Department.company_id == user.company_id,
        )
    )
    if not department:
        raise HTTPException(status_code=404, detail="Departman bulunamadı.")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(department, key, value.strip() if key == "name" and value else value)
    db.commit()
    db.refresh(department)
    return department

@router.delete("/{department_id}", status_code=204)
def delete_department(
    department_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    department = db.scalar(
        select(Department).where(
            Department.id == department_id,
            Department.company_id == user.company_id,
        )
    )
    if not department:
        raise HTTPException(status_code=404, detail="Departman bulunamadı.")
    db.delete(department)
    db.commit()
    return Response(status_code=204)
