"""Reusable database access and event logging functions."""

from datetime import datetime
from typing import List, Optional, Tuple

from sqlalchemy import desc, func
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models import HoneypotEvent
from app.utils import ensure_utc, get_utc_now, logger


def create_event(
    db: Session,
    *,
    source_ip: str,
    username: str,
    auth_status: str,
    event_source: str,
    threat_level: str,
    threat_reason: str,
    timestamp: Optional[datetime] = None,
) -> HoneypotEvent:
    """Persist a new honeypot event to SQLite."""
    try:
        event = HoneypotEvent(
            source_ip=source_ip,
            username=username,
            timestamp=ensure_utc(timestamp) if timestamp else get_utc_now(),
            auth_status=auth_status,
            event_source=event_source,
            threat_level=threat_level,
            threat_reason=threat_reason,
        )
        db.add(event)
        db.commit()
        db.refresh(event)
        return event
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("Database error while creating event: %s", exc)
        raise


def get_events(
    db: Session,
    *,
    source_ip: Optional[str] = None,
    username: Optional[str] = None,
    auth_status: Optional[str] = None,
    threat_level: Optional[str] = None,
    event_source: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = 100,
    offset: int = 0,
) -> Tuple[int, List[HoneypotEvent]]:
    """Query honeypot events with optional filters, returning (total_count, events)."""
    try:
        query = db.query(HoneypotEvent)

        if source_ip:
            query = query.filter(HoneypotEvent.source_ip.contains(source_ip.strip()))
        if username:
            query = query.filter(HoneypotEvent.username.ilike(f"%{username.strip()}%"))
        if auth_status:
            query = query.filter(HoneypotEvent.auth_status == auth_status)
        if threat_level:
            query = query.filter(HoneypotEvent.threat_level == threat_level)
        if event_source:
            query = query.filter(HoneypotEvent.event_source == event_source)
        if start_date:
            query = query.filter(HoneypotEvent.timestamp >= ensure_utc(start_date))
        if end_date:
            query = query.filter(HoneypotEvent.timestamp <= ensure_utc(end_date))

        total = query.count()
        events = (
            query.order_by(desc(HoneypotEvent.timestamp))
            .offset(offset)
            .limit(limit)
            .all()
        )
        return total, events
    except SQLAlchemyError as exc:
        logger.error("Database error while querying events: %s", exc)
        raise


def get_ip_events(db: Session, source_ip: str) -> List[HoneypotEvent]:
    """Retrieve all events for a specific IP address ordered by most recent first."""
    try:
        return (
            db.query(HoneypotEvent)
            .filter(HoneypotEvent.source_ip == source_ip.strip())
            .order_by(desc(HoneypotEvent.timestamp))
            .all()
        )
    except SQLAlchemyError as exc:
        logger.error("Database error while fetching IP events for %s: %s", source_ip, exc)
        raise


def get_recent_events_for_ip(
    db: Session, source_ip: str, since: datetime
) -> List[HoneypotEvent]:
    """Fetch events for a given IP since a UTC timestamp."""
    try:
        return (
            db.query(HoneypotEvent)
            .filter(
                HoneypotEvent.source_ip == source_ip,
                HoneypotEvent.timestamp >= ensure_utc(since),
            )
            .all()
        )
    except SQLAlchemyError as exc:
        logger.error("Database error while fetching recent IP events: %s", exc)
        raise


def get_basic_counts(db: Session) -> dict:
    """Return aggregate counts for total, unique IPs, failed, and success attempts."""
    try:
        total = db.query(func.count(HoneypotEvent.id)).scalar() or 0
        unique_ips = db.query(func.count(func.distinct(HoneypotEvent.source_ip))).scalar() or 0
        failed = (
            db.query(func.count(HoneypotEvent.id))
            .filter(HoneypotEvent.auth_status == "Failed")
            .scalar()
            or 0
        )
        success = (
            db.query(func.count(HoneypotEvent.id))
            .filter(HoneypotEvent.auth_status == "Success")
            .scalar()
            or 0
        )
        return {
            "total_attempts": total,
            "unique_ips": unique_ips,
            "failed_attempts": failed,
            "success_attempts": success,
        }
    except SQLAlchemyError as exc:
        logger.error("Database error while computing basic counts: %s", exc)
        raise
