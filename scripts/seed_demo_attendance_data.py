from __future__ import annotations

import argparse
import json
import random
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path

import numpy as np
from sqlalchemy import delete, select

ROOT_DIR = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.database import Base, SessionLocal, engine  # noqa: E402
from app.models.entities import AttendanceRecord, Department, Device, Employee, FaceProfile  # noqa: E402
from app.utils.crypto import encrypt_text  # noqa: E402


DEPARTMENTS = [
    {"name": "行政人事部", "leader": "王一诺"},
    {"name": "技术研发部", "leader": "陈嘉诚"},
    {"name": "产品运营部", "leader": "林思远"},
    {"name": "财务综合部", "leader": "赵清雅"},
]

DEVICES = [
    {
        "device_code": "FACE-GATE-01",
        "device_name": "一楼大厅人脸打卡机",
        "location": "办公楼一楼大厅",
        "ip_address": "192.168.10.21",
    },
    {
        "device_code": "FACE-GATE-02",
        "device_name": "研发区入口人脸打卡机",
        "location": "办公楼三楼研发区",
        "ip_address": "192.168.10.22",
    },
]

EMPLOYEES = [
    ("DEMO1001", "王一诺", "女", "13810001001", "行政人事部", "人事主管", date(2024, 3, 4)),
    ("DEMO1002", "陈嘉诚", "男", "13810001002", "技术研发部", "后端工程师", date(2023, 7, 17)),
    ("DEMO1003", "林思远", "男", "13810001003", "产品运营部", "产品经理", date(2024, 1, 8)),
    ("DEMO1004", "赵清雅", "女", "13810001004", "财务综合部", "财务专员", date(2022, 11, 21)),
    ("DEMO1005", "周明轩", "男", "13810001005", "技术研发部", "算法工程师", date(2023, 4, 10)),
    ("DEMO1006", "刘语桐", "女", "13810001006", "产品运营部", "运营专员", date(2024, 5, 13)),
    ("DEMO1007", "孙浩然", "男", "13810001007", "行政人事部", "行政专员", date(2023, 9, 1)),
    ("DEMO1008", "高若琳", "女", "13810001008", "技术研发部", "前端工程师", date(2024, 2, 26)),
    ("DEMO1009", "马子涵", "男", "13810001009", "产品运营部", "测试工程师", date(2023, 12, 4)),
    ("DEMO1010", "许安琪", "女", "13810001010", "财务综合部", "出纳", date(2024, 6, 3)),
]


def normalized_feature(seed: int, size: int = 128) -> list[float]:
    rng = np.random.default_rng(seed)
    vector = rng.normal(0, 1, size).astype(np.float32)
    vector /= np.linalg.norm(vector) + 1e-12
    return [round(float(value), 8) for value in vector]


def encrypted_feature(seed: int) -> str:
    return encrypt_text(json.dumps(normalized_feature(seed), separators=(",", ":")))


def upsert_department(db, item: dict[str, str]) -> Department:
    department = db.scalar(select(Department).where(Department.name == item["name"]))
    if department is None:
        department = Department(**item)
        db.add(department)
        db.flush()
    else:
        department.leader = item["leader"]
        department.status = True
    return department


def upsert_device(db, item: dict[str, str]) -> Device:
    device = db.scalar(select(Device).where(Device.device_code == item["device_code"]))
    if device is None:
        device = Device(**item, status=True, last_online_at=datetime.now())
        db.add(device)
        db.flush()
    else:
        device.device_name = item["device_name"]
        device.location = item["location"]
        device.ip_address = item["ip_address"]
        device.status = True
        device.last_online_at = datetime.now()
    return device


def upsert_employee(db, row: tuple, department_map: dict[str, Department]) -> Employee:
    employee_no, name, gender, phone, department_name, position, hire_date = row
    employee = db.scalar(select(Employee).where(Employee.employee_no == employee_no))
    values = {
        "name": name,
        "gender": gender,
        "phone": phone,
        "department_id": department_map[department_name].id,
        "position": position,
        "hire_date": hire_date,
        "status": True,
    }
    if employee is None:
        employee = Employee(employee_no=employee_no, **values)
        db.add(employee)
        db.flush()
    else:
        for key, value in values.items():
            setattr(employee, key, value)
    return employee


def upsert_face_profile(db, employee: Employee, index: int) -> None:
    profile = db.scalar(select(FaceProfile).where(FaceProfile.employee_id == employee.id))
    values = {
        "feature_vector": encrypted_feature(20260512 + index),
        "feature_version": "opencv_sface_demo_seed",
        "sample_count": 5,
        "quality_score": round(0.88 + (index % 7) * 0.012, 3),
        "encrypted_flag": True,
        "updated_at": datetime.now(),
    }
    if profile is None:
        db.add(FaceProfile(employee_id=employee.id, **values))
    else:
        for key, value in values.items():
            setattr(profile, key, value)


def workdays_until(end_date: date, count: int) -> list[date]:
    days: list[date] = []
    current = end_date
    while len(days) < count:
        if current.weekday() < 5:
            days.append(current)
        current -= timedelta(days=1)
    return list(reversed(days))


def check_datetime(record_day: date, base_time: time, offset_minutes: int) -> datetime:
    return datetime.combine(record_day, base_time) + timedelta(minutes=offset_minutes)


def seed_attendance_records(db, employees: list[Employee], devices: list[Device], days: int) -> int:
    employee_ids = [employee.id for employee in employees]
    db.execute(delete(AttendanceRecord).where(AttendanceRecord.employee_id.in_(employee_ids)))

    rng = random.Random(20260512)
    total = 0
    for day_index, record_day in enumerate(workdays_until(date.today(), days)):
        for employee_index, employee in enumerate(employees):
            pattern = (day_index + employee_index) % 12
            on_offset = rng.randint(-24, 7)
            off_offset = rng.randint(8, 42)
            on_result = "on_time"
            off_result = "on_time"

            if pattern == 3:
                on_offset = rng.randint(12, 28)
                on_result = "late"
            elif pattern == 8:
                off_offset = rng.randint(-35, -12)
                off_result = "early_leave"
            elif pattern == 11:
                on_offset = rng.randint(18, 40)
                on_result = "late"
                off_offset = rng.randint(-40, -18)
                off_result = "early_leave"

            device = devices[(employee_index + day_index) % len(devices)]
            quality = 0.86 + ((employee_index + day_index) % 10) * 0.01
            score = 0.91 + ((employee_index * 3 + day_index) % 8) * 0.008

            db.add(
                AttendanceRecord(
                    employee_id=employee.id,
                    record_date=record_day,
                    check_time=check_datetime(record_day, time(9, 0), on_offset),
                    check_type="on_duty",
                    result_type=on_result,
                    similarity_score=round(score, 3),
                    device_id=device.id,
                    remark=f"demo normal workday sample; quality={quality:.3f}",
                )
            )
            db.add(
                AttendanceRecord(
                    employee_id=employee.id,
                    record_date=record_day,
                    check_time=check_datetime(record_day, time(18, 0), off_offset),
                    check_type="off_duty",
                    result_type=off_result,
                    similarity_score=round(score - 0.01, 3),
                    device_id=device.id,
                    remark=f"demo normal workday sample; quality={quality - 0.01:.3f}",
                )
            )
            total += 2

            if pattern == 5:
                db.add(
                    AttendanceRecord(
                        employee_id=employee.id,
                        record_date=record_day,
                        check_time=check_datetime(record_day, time(12, 30), rng.randint(-8, 8)),
                        check_type="extra",
                        result_type="duplicate",
                        similarity_score=round(score - 0.02, 3),
                        device_id=device.id,
                        remark="demo duplicate/noon verification sample",
                    )
                )
                total += 1
    return total


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed demo employees, face profiles, devices, and attendance records.")
    parser.add_argument("--days", type=int, default=15, help="Number of recent workdays to create.")
    args = parser.parse_args()

    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        department_map = {item["name"]: upsert_department(db, item) for item in DEPARTMENTS}
        devices = [upsert_device(db, item) for item in DEVICES]
        employees = [upsert_employee(db, row, department_map) for row in EMPLOYEES]
        for index, employee in enumerate(employees):
            upsert_face_profile(db, employee, index)
        total_records = seed_attendance_records(db, employees, devices, args.days)
        db.commit()

    print(
        f"Seeded {len(department_map)} departments, {len(devices)} devices, "
        f"{len(employees)} demo employees, and {total_records} attendance records."
    )


if __name__ == "__main__":
    main()
