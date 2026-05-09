from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


class RobotPulse(Base):
    __tablename__ = "robot_pulses"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    robot_id: Mapped[int] = mapped_column(ForeignKey("rail_robots.id", ondelete="CASCADE"), nullable=False)
    battery_pct: Mapped[int] = mapped_column(Integer, nullable=False)
    speed_kmh: Mapped[float] = mapped_column(Float, nullable=False)
    track_point: Mapped[str] = mapped_column(String(80), nullable=False)
    temperature_c: Mapped[float] = mapped_column(Float, nullable=False)
    sensor_state: Mapped[str] = mapped_column(String(60), nullable=False)
    health_note: Mapped[str] = mapped_column(Text, nullable=False)
    online_flag: Mapped[str] = mapped_column(String(10), nullable=False)
    reported_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    robot: Mapped["RailRobot"] = relationship(back_populates="pulses")

