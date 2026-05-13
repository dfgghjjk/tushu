from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.core.database import get_db
from app.models.entities import Department, Employee, FaceProfile, UserAccount
from app.schemas.common import MessageResponse
from app.schemas.employee import EmployeeCreate, EmployeeOut, EmployeeUpdate
from app.services.audit import write_audit_log


router = APIRouter()


def _to_employee_out(employee: Employee) -> EmployeeOut:
    return EmployeeOut(
        id=employee.id,
        employee_no=employee.employee_no,
        name=employee.name,
        gender=employee.gender,
        phone=employee.phone,
        department_id=employee.department_id,
        department_name=employee.department.name if employee.department else None,
        position=employee.position,
        hire_date=employee.hire_date,
        status=employee.status,
        created_at=employee.created_at,
        has_face_profile=employee.face_profile is not None,
    )


@router.get("", response_model=list[EmployeeOut])
def list_employees(
    db: Session = Depends(get_db),
    _: UserAccount = Depends(get_current_admin),
) -> list[EmployeeOut]:
    employees = list(db.scalars(select(Employee).order_by(Employee.id.asc())).unique().all())
    return [_to_employee_out(employee) for employee in employees]


@router.post("", response_model=EmployeeOut, status_code=status.HTTP_201_CREATED)
def create_employee(
    payload: EmployeeCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: UserAccount = Depends(get_current_admin),
) -> EmployeeOut:
    existing = db.scalar(select(Employee).where(Employee.employee_no == payload.employee_no))
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Employee number already exists.")

    if payload.department_id is not None and db.get(Department, payload.department_id) is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Department not found.")

    employee = Employee(**payload.model_dump())
    db.add(employee)
    db.commit()
    db.refresh(employee)
    write_audit_log(db, "employee", "create", f"Created employee {employee.name}.", request, current_user.id)
    return _to_employee_out(employee)


@router.put("/{employee_id}", response_model=EmployeeOut)
def update_employee(
    employee_id: int,
    payload: EmployeeUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: UserAccount = Depends(get_current_admin),
) -> EmployeeOut:
    employee = db.get(Employee, employee_id)
    if employee is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found.")

    values = payload.model_dump(exclude_unset=True)
    if "department_id" in values and values["department_id"] is not None and db.get(Department, values["department_id"]) is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Department not found.")

    for field, value in values.items():
        setattr(employee, field, value)

    db.commit()
    db.refresh(employee)
    write_audit_log(db, "employee", "update", f"Updated employee {employee.name}.", request, current_user.id)
    return _to_employee_out(employee)


@router.delete("/{employee_id}", response_model=MessageResponse)
def delete_employee(
    employee_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: UserAccount = Depends(get_current_admin),
) -> MessageResponse:
    employee = db.get(Employee, employee_id)
    if employee is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found.")

    if employee.face_profile is not None:
        db.delete(employee.face_profile)

    name = employee.name
    db.delete(employee)
    db.commit()
    write_audit_log(db, "employee", "delete", f"Deleted employee {name}.", request, current_user.id)
    return MessageResponse(message="Employee deleted successfully.")
