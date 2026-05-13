from datetime import time

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import get_password_hash
from app.models.entities import AttendanceRule, Department, SystemConfig, UserAccount


def seed_initial_data(db: Session) -> None:
    default_department = db.scalar(select(Department).where(Department.name == "总部"))
    if default_department is None:
        db.add(Department(name="总部", leader="管理员"))
        db.commit()

    admin = db.scalar(select(UserAccount).where(UserAccount.username == "admin"))
    if admin is None:
        db.add(
            UserAccount(
                username="admin",
                password_hash=get_password_hash("admin123"),
                role="super_admin",
            )
        )
        db.commit()

    rule = db.scalar(select(AttendanceRule).where(AttendanceRule.rule_name == "默认班次"))
    if rule is None:
        db.add(
            AttendanceRule(
                rule_name="默认班次",
                on_duty_time=time(hour=9, minute=0),
                off_duty_time=time(hour=18, minute=0),
                late_threshold_minutes=10,
                early_leave_threshold_minutes=10,
                workdays="1,2,3,4,5",
                status=True,
            )
        )
        db.commit()

    threshold = db.scalar(select(SystemConfig).where(SystemConfig.config_key == "recognition_threshold"))
    if threshold is None:
        db.add(
            SystemConfig(
                config_key="recognition_threshold",
                config_value=str(get_settings().recognition_threshold),
                description="Default cosine similarity threshold.",
            )
        )
        db.commit()
