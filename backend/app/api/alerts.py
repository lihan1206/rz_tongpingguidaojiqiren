from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.db import get_db
from app.models.alert import AlertRecord
from app.models.user import OpsUser
from app.schemas.common import AlertClosePayload, AlertRead

router = APIRouter(prefix="/api/alerts", tags=["告警"])


@router.get("", response_model=list[AlertRead])
def list_alerts(
    _: OpsUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[AlertRecord]:
    return db.query(AlertRecord).order_by(AlertRecord.created_at.desc()).all()


@router.patch("/{alert_id}/close", response_model=AlertRead)
def close_alert(
    alert_id: int,
    payload: AlertClosePayload,
    _: OpsUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AlertRecord:
    alert = db.query(AlertRecord).filter(AlertRecord.id == alert_id).first()
    if alert is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="告警不存在")
    alert.deal_state = "已处理"
    alert.handler_name = payload.handler_name
    alert.finished_at = datetime.utcnow()
    db.commit()
    db.refresh(alert)
    return alert

