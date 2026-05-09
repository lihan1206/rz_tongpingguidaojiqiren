from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.db import get_db
from app.models.command import CommandTicket
from app.models.robot import RailRobot
from app.models.user import OpsUser
from app.schemas.common import CommandCreate, CommandRead

router = APIRouter(prefix="/api/commands", tags=["指令"])


@router.get("", response_model=list[CommandRead])
def list_commands(
    _: OpsUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[CommandTicket]:
    return db.query(CommandTicket).order_by(CommandTicket.created_at.desc()).all()


@router.post("", response_model=CommandRead, status_code=status.HTTP_201_CREATED)
def create_command(
    payload: CommandCreate,
    _: OpsUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CommandTicket:
    robot = db.query(RailRobot).filter(RailRobot.id == payload.robot_id).first()
    if robot is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="设备不存在")

    ticket = CommandTicket(**payload.model_dump())
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket

