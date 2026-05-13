from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.core.database import get_db
from app.models.entities import Employee, FaceProfile, UserAccount
from app.repositories.face_repository import get_face_profile_by_employee
from app.schemas.common import MessageResponse
from app.schemas.face import FaceProfileOut, FaceRegisterRequest
from app.services.attendance_service import register_face_profile
from app.services.audit import write_audit_log


router = APIRouter()


@router.post("/register", response_model=FaceProfileOut, status_code=status.HTTP_201_CREATED)
def register_face(
    payload: FaceRegisterRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: UserAccount = Depends(get_current_admin),
) -> FaceProfile:
    employee = db.get(Employee, payload.employee_id)
    if employee is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found.")

    profile = register_face_profile(db, employee, payload.image_base64, payload.sample_count)
    write_audit_log(db, "face", "register", f"Registered face for employee {employee.name}.", request, current_user.id)
    return profile


@router.get("/{employee_id}", response_model=FaceProfileOut)
def get_face_profile(
    employee_id: int,
    db: Session = Depends(get_db),
    _: UserAccount = Depends(get_current_admin),
) -> FaceProfile:
    profile = get_face_profile_by_employee(db, employee_id)
    if profile is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Face profile not found.")
    return profile


@router.put("/{employee_id}", response_model=FaceProfileOut)
def update_face_profile(
    employee_id: int,
    payload: FaceRegisterRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: UserAccount = Depends(get_current_admin),
) -> FaceProfile:
    employee = db.get(Employee, employee_id)
    if employee is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found.")

    profile = register_face_profile(db, employee, payload.image_base64, payload.sample_count)
    write_audit_log(db, "face", "update", f"Updated face for employee {employee.name}.", request, current_user.id)
    return profile


@router.delete("/{employee_id}", response_model=MessageResponse)
def delete_face_profile(
    employee_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: UserAccount = Depends(get_current_admin),
) -> MessageResponse:
    profile = get_face_profile_by_employee(db, employee_id)
    if profile is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Face profile not found.")

    db.delete(profile)
    db.commit()
    write_audit_log(db, "face", "delete", f"Deleted face profile for employee {employee_id}.", request, current_user.id)
    return MessageResponse(message="Face profile deleted successfully.")
