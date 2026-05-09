from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


class CommandTicket(Base):
    __tablename__ = "command_tickets"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    robot_id: Mapped[int] = mapped_column(ForeignKey("rail_robots.id", ondelete="CASCADE"), nullable=False)
    command_name: Mapped[str] = mapped_column(String(50), nullable=False)
    command_body: Mapped[str] = mapped_column(Text, nullable=False)
    send_status: Mapped[str] = mapped_column(String(20), default="已下发", nullable=False)
    sender: Mapped[str] = mapped_column(String(60), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    robot: Mapped["RailRobot"] = relationship(back_populates="commands")

