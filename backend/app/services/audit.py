from fastapi import Request
from sqlalchemy.orm import Session

from app.models.entities import OperationLog


def write_audit_log(
    db: Session,
    module: str,
    action: str,
    detail: str,
    request: Request | None = None,
    user_id: int | None = None,
) -> None:
    request_ip = request.client.host if request and request.client else None
    db.add(
        OperationLog(
            user_id=user_id,
            module=module,
            action=action,
            request_ip=request_ip,
            detail=detail,
        )
    )
    db.commit()
