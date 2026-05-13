from fastapi import APIRouter

from app.api.routes import attendance, auth, departments, employees, faces, reports, settings


api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(departments.router, prefix="/departments", tags=["departments"])
api_router.include_router(employees.router, prefix="/employees", tags=["employees"])
api_router.include_router(faces.router, prefix="/faces", tags=["faces"])
api_router.include_router(attendance.router, prefix="/attendance", tags=["attendance"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])
api_router.include_router(settings.router, prefix="/settings", tags=["settings"])
