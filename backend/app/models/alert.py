from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


class AlertRecord(Base):
    __tablename__ = "alert_records"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    robot_id: Mapped[int] = mapped_column(ForeignKey("rail_robots.id", ondelete="CASCADE"), nullable=False)
    alert_type: Mapped[str] = mapped_column(String(50), nullable=False)
    level_text: Mapped[str] = mapped_column(String(20), nullable=False)
    detail_text: Mapped[str] = mapped_column(Text, nullable=False)
    deal_state: Mapped[str] = mapped_column(String(20), default="待处理", nullable=False)
    handler_name: Mapped[str | None] = mapped_column(String(60), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    robot: Mapped["RailRobot"] = relationship(back_populates="alerts")

