from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.entities import FaceProfile


def list_face_profiles(db: Session) -> list[FaceProfile]:
    stmt = select(FaceProfile).options(joinedload(FaceProfile.employee))
    return list(db.scalars(stmt).all())


def get_face_profile_by_employee(db: Session, employee_id: int) -> FaceProfile | None:
    stmt = select(FaceProfile).where(FaceProfile.employee_id == employee_id)
    return db.scalar(stmt)
