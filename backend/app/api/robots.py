from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.db import get_db
from app.models.alert import AlertRecord
from app.models.robot import RailRobot
from app.models.status_log import RobotPulse
from app.models.user import OpsUser
from app.schemas.common import RobotCreate, RobotHeartbeat, RobotRead, RobotUpdate

router = APIRouter(prefix="/api/robots", tags=["机器人"])


def _get_robot_or_404(db: Session, robot_id: int) -> RailRobot:
    robot = db.query(RailRobot).filter(RailRobot.id == robot_id).first()
    if robot is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="未找到机器人")
    return robot


def _save_alert_if_needed(db: Session, robot: RailRobot) -> None:
    problems: list[tuple[str, str, str]] = []
    if robot.battery_pct < 20:
        problems.append(("低电量", "高", f"{robot.title} 当前电量仅剩 {robot.battery_pct}%"))
    if robot.temperature_c >= 75:
        problems.append(("温度异常", "中", f"{robot.title} 当前温度 {robot.temperature_c:.1f}°C"))
    if robot.sensor_state != "正常":
        problems.append(("传感器异常", "高", f"{robot.title} 传感器状态为 {robot.sensor_state}"))
    if not robot.online_flag:
        problems.append(("离线告警", "高", f"{robot.title} 已离线，请尽快排查"))

    for alert_type, level_text, detail_text in problems:
        opened = (
            db.query(AlertRecord)
            .filter(
                AlertRecord.robot_id == robot.id,
                AlertRecord.alert_type == alert_type,
                AlertRecord.deal_state == "待处理",
            )
            .first()
        )
        if opened is None:
            db.add(
                AlertRecord(
                    robot_id=robot.id,
                    alert_type=alert_type,
                    level_text=level_text,
                    detail_text=detail_text,
                )
            )


@router.get("", response_model=list[RobotRead])
def list_robots(
    _: OpsUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[RailRobot]:
    return db.query(RailRobot).order_by(RailRobot.created_at.desc()).all()


@router.post("", response_model=RobotRead, status_code=status.HTTP_201_CREATED)
def create_robot(
    payload: RobotCreate,
    _: OpsUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RailRobot:
    existed = db.query(RailRobot).filter(RailRobot.robot_code == payload.robot_code).first()
    if existed:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="设备编号已存在")

    robot = RailRobot(**payload.model_dump())
    db.add(robot)
    db.flush()
    db.add(
        RobotPulse(
            robot_id=robot.id,
            battery_pct=robot.battery_pct,
            speed_kmh=robot.speed_kmh,
            track_point=robot.track_point,
            temperature_c=robot.temperature_c,
            sensor_state=robot.sensor_state,
            health_note=robot.health_note,
            online_flag="在线",
        )
    )
    db.commit()
    db.refresh(robot)
    return robot


@router.put("/{robot_id}", response_model=RobotRead)
def update_robot(
    robot_id: int,
    payload: RobotUpdate,
    _: OpsUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RailRobot:
    robot = _get_robot_or_404(db, robot_id)
    duplicated = (
        db.query(RailRobot)
        .filter(RailRobot.robot_code == payload.robot_code, RailRobot.id != robot_id)
        .first()
    )
    if duplicated:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="设备编号已存在")

    for key, value in payload.model_dump().items():
        setattr(robot, key, value)
    robot.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(robot)
    return robot


@router.post("/{robot_id}/heartbeat", response_model=RobotRead)
def post_heartbeat(
    robot_id: int,
    payload: RobotHeartbeat,
    _: OpsUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RailRobot:
    robot = _get_robot_or_404(db, robot_id)
    robot.battery_pct = payload.battery_pct
    robot.speed_kmh = payload.speed_kmh
    robot.track_point = payload.track_point
    robot.temperature_c = payload.temperature_c
    robot.sensor_state = payload.sensor_state
    robot.health_note = payload.health_note
    robot.online_flag = payload.online_flag
    robot.last_heartbeat_at = datetime.utcnow()

    db.add(
        RobotPulse(
            robot_id=robot.id,
            battery_pct=payload.battery_pct,
            speed_kmh=payload.speed_kmh,
            track_point=payload.track_point,
            temperature_c=payload.temperature_c,
            sensor_state=payload.sensor_state,
            health_note=payload.health_note,
            online_flag="在线" if payload.online_flag else "离线",
        )
    )
    _save_alert_if_needed(db, robot)
    db.commit()
    db.refresh(robot)
    return robot


@router.delete("/{robot_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_robot(
    robot_id: int,
    _: OpsUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    robot = _get_robot_or_404(db, robot_id)
    db.delete(robot)
    db.commit()

