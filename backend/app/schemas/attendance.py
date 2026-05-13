from datetime import date, datetime

from pydantic import BaseModel

from app.schemas.common import ORMBaseModel


class AttendanceCheckRequest(BaseModel):
    image_base64: str
    device_id: int | None = None


class AttendanceRecordOut(ORMBaseModel):
    id: int
    employee_id: int
    employee_name: str | None = None
    employee_no: str | None = None
    record_date: date
    check_time: datetime
    check_type: str
    result_type: str
    similarity_score: float
    device_id: int | None = None
    remark: str | None = None


class AttendanceDecision(BaseModel):
    matched: bool
    employee_id: int | None = None
    employee_name: str | None = None
    employee_no: str | None = None
    similarity_score: float
    quality_score: float
    result_type: str | None = None
    check_type: str | None = None
    message: str


class TodayOverview(BaseModel):
    date: date
    total_records: int
    on_time: int
    late: int
    early_leave: int
    duplicate: int
