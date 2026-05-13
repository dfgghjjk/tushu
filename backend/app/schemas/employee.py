from datetime import date, datetime

from pydantic import BaseModel

from app.schemas.common import ORMBaseModel


class EmployeeBase(BaseModel):
    employee_no: str
    name: str
    gender: str | None = None
    phone: str | None = None
    department_id: int | None = None
    position: str | None = None
    hire_date: date | None = None
    status: bool = True


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(BaseModel):
    employee_no: str | None = None
    name: str | None = None
    gender: str | None = None
    phone: str | None = None
    department_id: int | None = None
    position: str | None = None
    hire_date: date | None = None
    status: bool | None = None


class EmployeeOut(ORMBaseModel):
    id: int
    employee_no: str
    name: str
    gender: str | None = None
    phone: str | None = None
    department_id: int | None = None
    department_name: str | None = None
    position: str | None = None
    hire_date: date | None = None
    status: bool
    created_at: datetime
    has_face_profile: bool = False
