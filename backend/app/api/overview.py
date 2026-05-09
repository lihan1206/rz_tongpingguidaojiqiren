from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.db import get_db
from app.models.alert import AlertRecord
from app.models.command import CommandTicket
from app.models.robot import RailRobot
from app.models.user import OpsUser
from app.schemas.common import OverviewData

router = APIRouter(prefix="/api/overview", tags=["概览"])


@router.get("", response_model=OverviewData)
def get_overview(
    _: OpsUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OverviewData:
    robots = db.query(RailRobot).order_by(RailRobot.created_at.desc()).all()
    alerts = (
        db.query(AlertRecord)
        .order_by(AlertRecord.created_at.desc())
        .limit(6)
        .all()
    )
    today = datetime.utcnow().date()
    cmds = db.query(CommandTicket).all()
    avg_battery = round(sum(item.battery_pct for item in robots) / len(robots)) if robots else 0
    return OverviewData(
        total_robots=len(robots),
        online_robots=sum(1 for item in robots if item.online_flag),
        open_alerts=db.query(AlertRecord).filter(AlertRecord.deal_state == "待处理").count(),
        today_commands=sum(1 for item in cmds if item.created_at.date() == today),
        avg_battery=avg_battery,
        latest_alerts=[
            {
                "id": item.id,
                "robot_id": item.robot_id,
                "alert_type": item.alert_type,
                "level_text": item.level_text,
                "detail_text": item.detail_text,
                "deal_state": item.deal_state,
                "created_at": item.created_at,
            }
            for item in alerts
        ],
        robots=[
            {
                "id": item.id,
                "title": item.title,
                "robot_code": item.robot_code,
                "online_flag": item.online_flag,
                "battery_pct": item.battery_pct,
                "track_point": item.track_point,
                "temperature_c": item.temperature_c,
                "sensor_state": item.sensor_state,
                "health_note": item.health_note,
                "last_heartbeat_at": item.last_heartbeat_at,
            }
            for item in robots
        ],
    )

