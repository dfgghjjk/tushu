import json
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timedelta

import numpy as np
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.entities import AttendanceRecord, AttendanceRule, Employee, FaceProfile, SystemConfig
from app.repositories.attendance_repository import get_employee_daily_records
from app.repositories.face_repository import get_face_profile_by_employee, list_face_profiles
from app.services.ai_client import AIServiceError, ai_client
from app.utils.crypto import decrypt_text, encrypt_text


settings = get_settings()


@dataclass
class RecognitionResult:
    matched: bool
    quality_score: float
    similarity_score: float
    employee: Employee | None = None
    face_profile: FaceProfile | None = None
    model_version: str | None = None
    message: str | None = None


def _vector_to_payload(vector: list[float]) -> str:
    return encrypt_text(json.dumps(vector))


def _payload_to_vector(payload: str) -> np.ndarray:
    decoded = json.loads(decrypt_text(payload))
    return np.array(decoded, dtype=np.float32)


def _cosine_similarity(left: np.ndarray, right: np.ndarray) -> float:
    left_norm = np.linalg.norm(left)
    right_norm = np.linalg.norm(right)
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return float(np.dot(left, right) / (left_norm * right_norm))


def _get_threshold(db: Session) -> float:
    config = db.scalar(select(SystemConfig).where(SystemConfig.config_key == "recognition_threshold"))
    if config is None:
        return settings.recognition_threshold
    return float(config.config_value)


def _get_active_rule(db: Session) -> AttendanceRule:
    rule = db.scalar(select(AttendanceRule).where(AttendanceRule.status.is_(True)).limit(1))
    if rule is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No active attendance rule configured.")
    return rule


def register_face_profile(
    db: Session,
    employee: Employee,
    image_base64: str,
    sample_count: int = 1,
) -> FaceProfile:
    try:
        extracted = ai_client.extract_feature(image_base64)
    except AIServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc

    encrypted_vector = _vector_to_payload(extracted["embedding"])
    profile = get_face_profile_by_employee(db, employee.id)

    if profile is None:
        profile = FaceProfile(
            employee_id=employee.id,
            feature_vector=encrypted_vector,
            sample_count=sample_count,
            quality_score=extracted["quality_score"],
            feature_version=extracted["model_version"],
            encrypted_flag=True,
        )
        db.add(profile)
    else:
        profile.feature_vector = encrypted_vector
        profile.sample_count = sample_count
        profile.quality_score = extracted["quality_score"]
        profile.feature_version = extracted["model_version"]
        profile.encrypted_flag = True

    db.commit()
    db.refresh(profile)
    return profile


def recognize_face(db: Session, image_base64: str) -> RecognitionResult:
    try:
        extracted = ai_client.extract_feature(image_base64)
    except AIServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc

    target_vector = np.array(extracted["embedding"], dtype=np.float32)
    threshold = _get_threshold(db)

    best_score = 0.0
    best_profile: FaceProfile | None = None
    best_employee: Employee | None = None

    for profile in list_face_profiles(db):
        if profile.employee is None or not profile.employee.status:
            continue
        stored_vector = _payload_to_vector(profile.feature_vector)
        score = _cosine_similarity(target_vector, stored_vector)
        if score > best_score:
            best_score = score
            best_profile = profile
            best_employee = profile.employee

    if best_profile is None or best_employee is None or best_score < threshold:
        return RecognitionResult(
            matched=False,
            quality_score=extracted["quality_score"],
            similarity_score=best_score,
            model_version=extracted["model_version"],
            message="No matching employee found.",
        )

    return RecognitionResult(
        matched=True,
        employee=best_employee,
        face_profile=best_profile,
        quality_score=extracted["quality_score"],
        similarity_score=best_score,
        model_version=extracted["model_version"],
        message="Matched successfully.",
    )


def _resolve_check_type(existing_records: list[AttendanceRecord]) -> str:
    if not any(record.check_type == "on_duty" for record in existing_records):
        return "on_duty"
    if not any(record.check_type == "off_duty" for record in existing_records):
        return "off_duty"
    return "extra"


def _resolve_result_type(rule: AttendanceRule, check_type: str, check_time: datetime) -> str:
    record_day = check_time.date()
    current = check_time
    on_duty_deadline = datetime.combine(record_day, rule.on_duty_time) + timedelta(minutes=rule.late_threshold_minutes)
    off_duty_deadline = datetime.combine(record_day, rule.off_duty_time) - timedelta(
        minutes=rule.early_leave_threshold_minutes
    )

    if check_type == "on_duty":
        return "late" if current > on_duty_deadline else "on_time"
    if check_type == "off_duty":
        return "early_leave" if current < off_duty_deadline else "on_time"
    return "duplicate"


def create_attendance_record(
    db: Session,
    image_base64: str,
    device_id: int | None = None,
    check_time: datetime | None = None,
) -> tuple[RecognitionResult, AttendanceRecord | None]:
    recognition = recognize_face(db, image_base64)
    if not recognition.matched or recognition.employee is None:
        return recognition, None

    now = check_time or datetime.now()
    rule = _get_active_rule(db)
    existing_records = get_employee_daily_records(db, recognition.employee.id, now.date())
    check_type = _resolve_check_type(existing_records)
    result_type = _resolve_result_type(rule, check_type, now)

    record = AttendanceRecord(
        employee_id=recognition.employee.id,
        record_date=now.date(),
        check_time=now,
        check_type=check_type,
        result_type=result_type,
        similarity_score=recognition.similarity_score,
        device_id=device_id,
        remark=f"quality={recognition.quality_score:.3f}",
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return recognition, record


def get_monthly_summary(db: Session, year: int, month: int) -> list[dict]:
    records = list(db.scalars(select(AttendanceRecord).order_by(AttendanceRecord.record_date.asc())).all())
    employees = {employee.id: employee for employee in db.scalars(select(Employee)).all()}
    summary: dict[int, dict] = defaultdict(
        lambda: {
            "employee_id": 0,
            "employee_no": "",
            "name": "",
            "total": 0,
            "late_count": 0,
            "early_count": 0,
            "on_time_count": 0,
        }
    )

    for record in records:
        if record.record_date.year != year or record.record_date.month != month:
            continue
        employee = employees.get(record.employee_id)
        if employee is None:
            continue
        row = summary[employee.id]
        row["employee_id"] = employee.id
        row["employee_no"] = employee.employee_no
        row["name"] = employee.name
        row["total"] += 1
        if record.result_type == "late":
            row["late_count"] += 1
        elif record.result_type == "early_leave":
            row["early_count"] += 1
        elif record.result_type == "on_time":
            row["on_time_count"] += 1

    return sorted(summary.values(), key=lambda item: item["employee_no"])


def get_today_overview(db: Session, target_date: date | None = None) -> dict:
    current_date = target_date or date.today()
    stmt = select(AttendanceRecord).where(AttendanceRecord.record_date == current_date)
    records = list(db.scalars(stmt).all())
    return {
        "date": current_date,
        "total_records": len(records),
        "on_time": sum(1 for item in records if item.result_type == "on_time"),
        "late": sum(1 for item in records if item.result_type == "late"),
        "early_leave": sum(1 for item in records if item.result_type == "early_leave"),
        "duplicate": sum(1 for item in records if item.result_type == "duplicate"),
    }
