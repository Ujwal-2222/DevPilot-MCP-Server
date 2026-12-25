from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, Float, DateTime, Text

from app.database import Base


class ToolExecution(Base):

    __tablename__ = "tool_executions"

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    tool_name = Column(
        String(100),
        nullable=False,
        index=True
    )

    repository = Column(
        String(255),
        nullable=True
    )

    status = Column(
        String(20),
        nullable=False
    )

    execution_time_ms = Column(
        Float,
        nullable=False
    )

    error_message = Column(
        Text,
        nullable=True
    )

    executed_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        nullable=False,
        index=True
    )

    def __repr__(self):
        return (
            f"<ToolExecution("
            f"tool={self.tool_name}, "
            f"status={self.status})>"
        )
