from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.core.database import get_db
from app.models.entities import Department, UserAccount
from app.schemas.common import MessageResponse
from app.schemas.department import DepartmentCreate, DepartmentOut, DepartmentUpdate
from app.services.audit import write_audit_log


router = APIRouter()


@router.get("", response_model=list[DepartmentOut])
def list_departments(
    db: Session = Depends(get_db),
    _: UserAccount = Depends(get_current_admin),
) -> list[Department]:
    return list(db.scalars(select(Department).order_by(Department.id.asc())).all())


@router.post("", response_model=DepartmentOut, status_code=status.HTTP_201_CREATED)
def create_department(
    payload: DepartmentCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: UserAccount = Depends(get_current_admin),
) -> Department:
    existing = db.scalar(select(Department).where(Department.name == payload.name))
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Department already exists.")

    department = Department(**payload.model_dump())
    db.add(department)
    db.commit()
    db.refresh(department)
    write_audit_log(db, "department", "create", f"Created department {department.name}.", request, current_user.id)
    return department


@router.put("/{department_id}", response_model=DepartmentOut)
def update_department(
    department_id: int,
    payload: DepartmentUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: UserAccount = Depends(get_current_admin),
) -> Department:
    department = db.get(Department, department_id)
    if department is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found.")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(department, field, value)

    db.commit()
    db.refresh(department)
    write_audit_log(db, "department", "update", f"Updated department {department.name}.", request, current_user.id)
    return department


@router.delete("/{department_id}", response_model=MessageResponse)
def delete_department(
    department_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: UserAccount = Depends(get_current_admin),
) -> MessageResponse:
    department = db.get(Department, department_id)
    if department is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found.")

    name = department.name
    db.delete(department)
    db.commit()
    write_audit_log(db, "department", "delete", f"Deleted department {name}.", request, current_user.id)
    return MessageResponse(message="Department deleted successfully.")
