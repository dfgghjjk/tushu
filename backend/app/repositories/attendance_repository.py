from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.entities import AttendanceRecord


def get_employee_daily_records(db: Session, employee_id: int, target_date: date) -> list[AttendanceRecord]:
    stmt = (
        select(AttendanceRecord)
        .where(AttendanceRecord.employee_id == employee_id, AttendanceRecord.record_date == target_date)
        .order_by(AttendanceRecord.check_time.asc())
    )
    return list(db.scalars(stmt).all())
