from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


class RailRobot(Base):
    __tablename__ = "rail_robots"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    robot_code: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    model_name: Mapped[str] = mapped_column(String(100), nullable=False)
    route_name: Mapped[str] = mapped_column(String(120), nullable=False)
    keeper: Mapped[str] = mapped_column(String(60), nullable=False)
    online_flag: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    battery_pct: Mapped[int] = mapped_column(Integer, default=100, nullable=False)
    speed_kmh: Mapped[float] = mapped_column(Float, default=0, nullable=False)
    track_point: Mapped[str] = mapped_column(String(80), default="A1", nullable=False)
    temperature_c: Mapped[float] = mapped_column(Float, default=30, nullable=False)
    sensor_state: Mapped[str] = mapped_column(String(60), default="正常", nullable=False)
    health_note: Mapped[str] = mapped_column(Text, default="运行平稳", nullable=False)
    last_heartbeat_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    pulses: Mapped[list["RobotPulse"]] = relationship(
        back_populates="robot",
        cascade="all, delete-orphan",
        order_by="desc(RobotPulse.reported_at)",
    )
    alerts: Mapped[list["AlertRecord"]] = relationship(back_populates="robot", cascade="all, delete-orphan")
    commands: Mapped[list["CommandTicket"]] = relationship(back_populates="robot", cascade="all, delete-orphan")
    maintenances: Mapped[list["MaintainOrder"]] = relationship(back_populates="robot", cascade="all, delete-orphan")

