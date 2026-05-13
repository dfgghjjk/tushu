from datetime import datetime

from pydantic import BaseModel

from app.schemas.common import ORMBaseModel


class DepartmentBase(BaseModel):
    name: str
    parent_id: int | None = None
    leader: str | None = None
    status: bool = True


class DepartmentCreate(DepartmentBase):
    pass


class DepartmentUpdate(BaseModel):
    name: str | None = None
    parent_id: int | None = None
    leader: str | None = None
    status: bool | None = None


class DepartmentOut(ORMBaseModel):
    id: int
    name: str
    parent_id: int | None = None
    leader: str | None = None
    status: bool
    created_at: datetime
