from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.core.database import get_db
from app.models.entities import SystemConfig, UserAccount
from app.schemas.setting import SettingItem, SettingUpdate
from app.services.audit import write_audit_log


router = APIRouter()


@router.get("", response_model=list[SettingItem])
def list_settings(
    db: Session = Depends(get_db),
    _: UserAccount = Depends(get_current_admin),
) -> list[SystemConfig]:
    return list(db.scalars(select(SystemConfig).order_by(SystemConfig.config_key.asc())).all())


@router.put("/{config_key}", response_model=SettingItem)
def update_setting(
    config_key: str,
    payload: SettingUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: UserAccount = Depends(get_current_admin),
) -> SystemConfig:
    config = db.scalar(select(SystemConfig).where(SystemConfig.config_key == config_key))
    if config is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Config not found.")

    config.config_value = payload.config_value
    db.commit()
    db.refresh(config)
    write_audit_log(db, "settings", "update", f"Updated setting {config_key}.", request, current_user.id)
    return config
