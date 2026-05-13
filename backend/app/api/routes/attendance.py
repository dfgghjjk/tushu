from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.core.database import get_db
from app.models.entities import AttendanceRecord, Employee, UserAccount
from app.schemas.attendance import AttendanceCheckRequest, AttendanceDecision, AttendanceRecordOut, TodayOverview
from app.services.attendance_service import create_attendance_record, get_today_overview, recognize_face


router = APIRouter()


def _to_record_out(record: AttendanceRecord, employee: Employee | None = None) -> AttendanceRecordOut:
    current_employee = employee or record.employee
    return AttendanceRecordOut(
        id=record.id,
        employee_id=record.employee_id,
        employee_name=current_employee.name if current_employee else None,
        employee_no=current_employee.employee_no if current_employee else None,
        record_date=record.record_date,
        check_time=record.check_time,
        check_type=record.check_type,
        result_type=record.result_type,
        similarity_score=record.similarity_score,
        device_id=record.device_id,
        remark=record.remark,
    )


@router.post("/recognize", response_model=AttendanceDecision)
def recognize(payload: AttendanceCheckRequest, db: Session = Depends(get_db)) -> AttendanceDecision:
    result = recognize_face(db, payload.image_base64)
    return AttendanceDecision(
        matched=result.matched,
        employee_id=result.employee.id if result.employee else None,
        employee_name=result.employee.name if result.employee else None,
        employee_no=result.employee.employee_no if result.employee else None,
        similarity_score=result.similarity_score,
        quality_score=result.quality_score,
        message=result.message or "",
    )


@router.post("/check-in", response_model=AttendanceDecision)
def check_in(payload: AttendanceCheckRequest, db: Session = Depends(get_db)) -> AttendanceDecision:
    recognition, record = create_attendance_record(db, payload.image_base64, payload.device_id)
    return AttendanceDecision(
        matched=recognition.matched,
        employee_id=recognition.employee.id if recognition.employee else None,
        employee_name=recognition.employee.name if recognition.employee else None,
        employee_no=recognition.employee.employee_no if recognition.employee else None,
        similarity_score=recognition.similarity_score,
        quality_score=recognition.quality_score,
        result_type=record.result_type if record else None,
        check_type=record.check_type if record else None,
        message=recognition.message or ("Attendance recorded." if record else "Recognition failed."),
    )


@router.get("/records", response_model=list[AttendanceRecordOut])
def list_records(
    target_date: date | None = None,
    db: Session = Depends(get_db),
    _: UserAccount = Depends(get_current_admin),
) -> list[AttendanceRecordOut]:
    stmt = select(AttendanceRecord).order_by(AttendanceRecord.check_time.desc())
    if target_date is not None:
        stmt = stmt.where(AttendanceRecord.record_date == target_date)
    records = list(db.scalars(stmt).all())
    return [_to_record_out(record) for record in records]


@router.get("/statistics", response_model=TodayOverview)
def attendance_statistics(
    target_date: date | None = None,
    db: Session = Depends(get_db),
    _: UserAccount = Depends(get_current_admin),
) -> TodayOverview:
    return TodayOverview(**get_today_overview(db, target_date))
