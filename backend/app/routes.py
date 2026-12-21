"""REST API routes for the Mini Honeypot & Threat Monitoring System."""

from collections import Counter, defaultdict
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.event_logger import get_basic_counts, get_events, get_ip_events
from app.honeypot_sim import (
    generate_sample_attack_activity,
    record_login_attempt,
    simulate_repeated_attempts,
)
from app.models import HoneypotEvent
from app.rate_limiter import rate_limit_dependency
from app.schemas import (
    EventListResponse,
    EventResponse,
    HourlyDistribution,
    IPActivityResponse,
    LoginAttemptRequest,
    RepeatedAttemptRequest,
    SampleAttackRequest,
    StatsResponse,
    SuspiciousIPSummary,
    TimeSeriesPoint,
    TrendsResponse,
    UsernameCount,
)
from app.threat_detector import get_suspicious_ip_summaries, summarize_ip_events
from app.utils import ensure_utc, is_valid_ip

router = APIRouter(prefix="/api", tags=["Honeypot API"])


@router.get("/health", summary="Health check")
def health_check():
    """Verify that the backend service is running."""
    return {"status": "ok", "service": "Mini Honeypot & Threat Monitoring System"}


@router.post(
    "/simulate",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit_dependency)],
    summary="Simulate a single SSH login attempt",
)
def simulate_login(payload: LoginAttemptRequest, db: Session = Depends(get_db)):
    """Record a simulated or externally received SSH login attempt."""
    event = record_login_attempt(
        db,
        source_ip=payload.source_ip,
        username=payload.username,
        auth_status=payload.auth_status,
        event_source=payload.event_source,
    )
    return event


@router.post(
    "/simulate/repeated",
    response_model=List[EventResponse],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit_dependency)],
    summary="Simulate repeated login attempts from one IP",
)
def simulate_repeated(payload: RepeatedAttemptRequest, db: Session = Depends(get_db)):
    """Generate a controlled burst of repeated login attempts from a single IP."""
    return simulate_repeated_attempts(
        db,
        source_ip=payload.source_ip,
        username=payload.username,
        count=payload.count,
        auth_status=payload.auth_status,
    )


@router.post(
    "/simulate/sample",
    response_model=List[EventResponse],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit_dependency)],
    summary="Generate realistic sample attack activity",
)
def simulate_sample(payload: SampleAttackRequest, db: Session = Depends(get_db)):
    """Populate the database with realistic simulated SSH honeypot events."""
    return generate_sample_attack_activity(db, count=payload.count)


@router.get("/events", response_model=EventListResponse, summary="Retrieve login events")
def list_events(
    source_ip: Optional[str] = Query(default=None, description="Filter by source IP"),
    username: Optional[str] = Query(default=None, description="Filter by username"),
    auth_status: Optional[str] = Query(default=None, pattern="^(Success|Failed)$"),
    threat_level: Optional[str] = Query(
        default=None, pattern="^(Normal|Suspicious|High Risk)$"
    ),
    event_source: Optional[str] = Query(default=None, pattern="^(simulated|external)$"),
    start_date: Optional[datetime] = Query(default=None, description="UTC start timestamp"),
    end_date: Optional[datetime] = Query(default=None, description="UTC end timestamp"),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    """Retrieve honeypot events with optional filtering and pagination."""
    total, events = get_events(
        db,
        source_ip=source_ip,
        username=username,
        auth_status=auth_status,
        threat_level=threat_level,
        event_source=event_source,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        offset=offset,
    )
    return EventListResponse(total=total, events=events)


@router.get("/stats", response_model=StatsResponse, summary="Retrieve event statistics")
def get_stats(db: Session = Depends(get_db)):
    """Return high-level metrics for the overview dashboard."""
    counts = get_basic_counts(db)
    suspicious_ips = get_suspicious_ip_summaries(db)
    high_risk_count = (
        db.query(HoneypotEvent).filter(HoneypotEvent.threat_level == "High Risk").count()
    )
    return StatsResponse(
        total_attempts=counts["total_attempts"],
        unique_ips=counts["unique_ips"],
        failed_attempts=counts["failed_attempts"],
        success_attempts=counts["success_attempts"],
        suspicious_ips_count=len(suspicious_ips),
        high_risk_count=high_risk_count,
    )


@router.get(
    "/suspicious-ips",
    response_model=List[SuspiciousIPSummary],
    summary="Retrieve suspicious IP addresses",
)
def list_suspicious_ips(db: Session = Depends(get_db)):
    """Return aggregated summaries for IPs flagged as Suspicious or High Risk."""
    return get_suspicious_ip_summaries(db)


@router.get(
    "/ip/{ip_address}",
    response_model=IPActivityResponse,
    summary="Retrieve individual IP activity",
)
def get_ip_activity(ip_address: str, db: Session = Depends(get_db)):
    """Return detailed event history and threat assessment for a single IP."""
    if not is_valid_ip(ip_address):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid IP address format.",
        )
    events = get_ip_events(db, ip_address)
    if not events:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No events found for IP {ip_address}.",
        )

    timestamps = [ensure_utc(e.timestamp) for e in events]
    failed = sum(1 for e in events if e.auth_status == "Failed")
    success = len(events) - failed
    level, reason = summarize_ip_events(ip_address, events)

    return IPActivityResponse(
        source_ip=ip_address,
        total_attempts=len(events),
        failed_attempts=failed,
        success_attempts=success,
        first_observed=min(timestamps),
        last_observed=max(timestamps),
        threat_level=level,
        reason=reason,
        events=events,
    )


@router.get("/trends", response_model=TrendsResponse, summary="Retrieve attack trends")
def get_trends(db: Session = Depends(get_db)):
    """Return aggregated time-series, username, and hourly distribution data."""
    events = db.query(HoneypotEvent).order_by(HoneypotEvent.timestamp.asc()).all()

    # Group by hour bucket (YYYY-MM-DD HH:00) for attempts over time
    time_buckets: dict[str, dict[str, int]] = defaultdict(
        lambda: {"total": 0, "failed": 0, "success": 0}
    )
    username_counter: Counter = Counter()
    hourly_counter: Counter = Counter()
    auth_breakdown = {"Success": 0, "Failed": 0}

    for ev in events:
        ts = ensure_utc(ev.timestamp)
        bucket_label = ts.strftime("%m-%d %H:00")
        time_buckets[bucket_label]["total"] += 1
        if ev.auth_status == "Failed":
            time_buckets[bucket_label]["failed"] += 1
            auth_breakdown["Failed"] += 1
        else:
            time_buckets[bucket_label]["success"] += 1
            auth_breakdown["Success"] += 1

        username_counter[ev.username] += 1
        hourly_counter[f"{ts.hour:02d}:00"] += 1

    attempts_over_time = [
        TimeSeriesPoint(
            label=label,
            total=vals["total"],
            failed=vals["failed"],
            success=vals["success"],
        )
        for label, vals in time_buckets.items()
    ]

    top_usernames = [
        UsernameCount(username=user, count=cnt)
        for user, cnt in username_counter.most_common(8)
    ]

    hourly_distribution = [
        HourlyDistribution(hour=f"{h:02d}:00", count=hourly_counter.get(f"{h:02d}:00", 0))
        for h in range(24)
    ]

    return TrendsResponse(
        attempts_over_time=attempts_over_time,
        top_usernames=top_usernames,
        hourly_distribution=hourly_distribution,
        auth_breakdown=auth_breakdown,
    )
