from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.db import get_db
from app.models.maintenance import MaintainOrder
from app.models.robot import RailRobot
from app.models.user import OpsUser
from app.schemas.common import MaintainCreate, MaintainRead, MaintainUpdate

router = APIRouter(prefix="/api/maintenances", tags=["维护"])


def _check_robot(db: Session, robot_id: int) -> None:
    robot = db.query(RailRobot).filter(RailRobot.id == robot_id).first()
    if robot is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="设备不存在")


@router.get("", response_model=list[MaintainRead])
def list_maintenances(
    _: OpsUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[MaintainOrder]:
    return db.query(MaintainOrder).order_by(MaintainOrder.created_at.desc()).all()


@router.post("", response_model=MaintainRead, status_code=status.HTTP_201_CREATED)
def create_maintenance(
    payload: MaintainCreate,
    _: OpsUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MaintainOrder:
    _check_robot(db, payload.robot_id)
    order = MaintainOrder(**payload.model_dump())
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


@router.put("/{item_id}", response_model=MaintainRead)
def update_maintenance(
    item_id: int,
    payload: MaintainUpdate,
    _: OpsUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MaintainOrder:
    _check_robot(db, payload.robot_id)
    order = db.query(MaintainOrder).filter(MaintainOrder.id == item_id).first()
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="维护记录不存在")
    for key, value in payload.model_dump().items():
        setattr(order, key, value)
    db.commit()
    db.refresh(order)
    return order


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_maintenance(
    item_id: int,
    _: OpsUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    order = db.query(MaintainOrder).filter(MaintainOrder.id == item_id).first()
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="维护记录不存在")
    db.delete(order)
    db.commit()

