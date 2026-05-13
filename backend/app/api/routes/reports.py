import csv
import io
from datetime import date

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.core.database import get_db
from app.schemas.report import MonthlySummaryRow
from app.services.attendance_service import get_monthly_summary, get_today_overview


router = APIRouter()


@router.get("/daily")
def daily_report(
    target_date: date | None = None,
    db: Session = Depends(get_db),
    _=Depends(get_current_admin),
) -> dict:
    return get_today_overview(db, target_date)


@router.get("/monthly", response_model=list[MonthlySummaryRow])
def monthly_report(
    year: int,
    month: int,
    db: Session = Depends(get_db),
    _=Depends(get_current_admin),
) -> list[dict]:
    return get_monthly_summary(db, year, month)


@router.get("/export")
def export_monthly_report(
    year: int,
    month: int,
    db: Session = Depends(get_db),
    _=Depends(get_current_admin),
) -> StreamingResponse:
    rows = get_monthly_summary(db, year, month)
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=["employee_id", "employee_no", "name", "total", "late_count", "early_count", "on_time_count"])
    writer.writeheader()
    writer.writerows(rows)
    stream.seek(0)
    filename = f"attendance-report-{year:04d}-{month:02d}.csv"
    return StreamingResponse(
        iter([stream.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
