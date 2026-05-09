from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


class MaintainOrder(Base):
    __tablename__ = "maintain_orders"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    robot_id: Mapped[int] = mapped_column(ForeignKey("rail_robots.id", ondelete="CASCADE"), nullable=False)
    engineer_name: Mapped[str] = mapped_column(String(60), nullable=False)
    issue_text: Mapped[str] = mapped_column(Text, nullable=False)
    solution_text: Mapped[str] = mapped_column(Text, nullable=False)
    maintain_way: Mapped[str] = mapped_column(String(30), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    robot: Mapped["RailRobot"] = relationship(back_populates="maintenances")

