"""Rule-based threat detection engine for SSH honeypot events."""

from collections import defaultdict
from datetime import timedelta
from typing import Dict, List, Tuple

from sqlalchemy.orm import Session

from app.config import settings
from app.event_logger import get_recent_events_for_ip
from app.models import HoneypotEvent
from app.schemas import SuspiciousIPSummary, ThreatLevel
from app.utils import ensure_utc, get_utc_now


def evaluate_event_threat(
    db: Session,
    *,
    source_ip: str,
    username: str,
    auth_status: str,
) -> Tuple[ThreatLevel, str]:
    """Evaluate the threat level and explanation for an incoming login attempt.

    Uses configurable thresholds from settings. Avoids claiming definitive
    malicious intent based solely on login frequency.
    """
    now = get_utc_now()
    window_start = now - timedelta(minutes=settings.detection_window_minutes)
    recent_events = get_recent_events_for_ip(db, source_ip, window_start)

    total_in_window = len(recent_events) + 1
    failed_in_window = sum(1 for e in recent_events if e.auth_status == "Failed") + (
        1 if auth_status == "Failed" else 0
    )

    reasons: List[str] = []
    level: ThreatLevel = "Normal"

    is_targeted_user = username.strip().lower() in {
        u.lower() for u in settings.suspicious_usernames
    }

    if total_in_window >= settings.high_risk_attempt_threshold:
        level = "High Risk"
        reasons.append(
            f"High-frequency activity: {total_in_window} login attempts in "
            f"{settings.detection_window_minutes} minutes"
        )
    elif total_in_window >= settings.repeated_attempt_threshold:
        level = "Suspicious"
        reasons.append(
            f"Repeated login attempts: {total_in_window} attempts in "
            f"{settings.detection_window_minutes} minutes"
        )

    if failed_in_window >= settings.high_risk_failed_threshold:
        level = "High Risk"
        reasons.append(
            f"Sustained brute-force pattern: {failed_in_window} failed attempts in "
            f"{settings.detection_window_minutes} minutes"
        )
    elif failed_in_window >= settings.brute_force_failed_threshold:
        if level != "High Risk":
            level = "Suspicious"
        reasons.append(
            f"Brute-force indicator: {failed_in_window} failed attempts in "
            f"{settings.detection_window_minutes} minutes"
        )

    if is_targeted_user:
        if level == "Normal":
            level = "Suspicious"
        reasons.append(f"Targeted commonly probed username '{username}'")

    if not reasons:
        return "Normal", "No suspicious indicators detected."

    explanation = "; ".join(reasons) + ". (Heuristic indicator only; requires analyst review.)"
    return level, explanation


def summarize_ip_events(source_ip: str, events: List[HoneypotEvent]) -> Tuple[ThreatLevel, str]:
    """Compute an overall threat level and reason for an IP's historical events."""
    if not events:
        return "Normal", "No events recorded."

    levels = [e.threat_level for e in events]
    if "High Risk" in levels:
        overall: ThreatLevel = "High Risk"
    elif "Suspicious" in levels:
        overall = "Suspicious"
    else:
        overall = "Normal"

    # Pick the most severe event's reason
    for target in ("High Risk", "Suspicious", "Normal"):
        for ev in events:
            if ev.threat_level == target:
                return overall, ev.threat_reason

    return overall, "No suspicious indicators detected."


def get_suspicious_ip_summaries(db: Session) -> List[SuspiciousIPSummary]:
    """Aggregate all IPs that have triggered Suspicious or High Risk classifications."""
    all_events = db.query(HoneypotEvent).all()
    grouped: Dict[str, List[HoneypotEvent]] = defaultdict(list)
    for ev in all_events:
        grouped[ev.source_ip].append(ev)

    summaries: List[SuspiciousIPSummary] = []
    for ip, evs in grouped.items():
        overall_level, reason = summarize_ip_events(ip, evs)
        if overall_level == "Normal":
            continue

        timestamps = [ensure_utc(e.timestamp) for e in evs]
        failed_count = sum(1 for e in evs if e.auth_status == "Failed")
        summaries.append(
            SuspiciousIPSummary(
                source_ip=ip,
                total_attempts=len(evs),
                failed_attempts=failed_count,
                first_observed=min(timestamps),
                last_observed=max(timestamps),
                threat_level=overall_level,
                reason=reason,
            )
        )

    # Sort High Risk first, then by total_attempts descending
    severity_rank = {"High Risk": 0, "Suspicious": 1, "Normal": 2}
    summaries.sort(key=lambda s: (severity_rank.get(s.threat_level, 2), -s.total_attempts))
    return summaries
