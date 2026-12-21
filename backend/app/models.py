"""SQLAlchemy ORM models for honeypot events."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.utils import get_utc_now


class HoneypotEvent(Base):
    """Represents a single SSH login attempt captured by the honeypot."""

    __tablename__ = "honeypot_events"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    source_ip: Mapped[str] = mapped_column(String(45), nullable=False, index=True)
    username: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=get_utc_now,
        index=True,
    )
    auth_status: Mapped[str] = mapped_column(String(16), nullable=False, index=True)
    event_source: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    threat_level: Mapped[str] = mapped_column(
        String(16), nullable=False, default="Normal", index=True
    )
    threat_reason: Mapped[str] = mapped_column(
        Text, nullable=False, default="No suspicious indicators detected."
    )

    __table_args__ = (
        Index("ix_events_ip_timestamp", "source_ip", "timestamp"),
        Index("ix_events_status_timestamp", "auth_status", "timestamp"),
    )
