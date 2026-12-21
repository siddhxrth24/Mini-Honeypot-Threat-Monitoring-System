"""SSH Honeypot Simulator module.

Simulates SSH login attempts, repeated brute-force bursts, and realistic
demonstration traffic. Never executes commands or stores plaintext passwords.
"""

import random
from datetime import datetime, timedelta
from typing import List, Optional

from sqlalchemy.orm import Session

from app.event_logger import create_event
from app.models import HoneypotEvent
from app.threat_detector import evaluate_event_threat
from app.utils import get_utc_now, logger

SAMPLE_IPS = [
    "185.220.101.42",
    "45.155.205.91",
    "91.132.147.203",
    "103.216.221.19",
    "192.168.1.105",
    "172.16.0.44",
    "203.0.113.77",
    "198.51.100.14",
]

SAMPLE_USERNAMES = [
    "root",
    "admin",
    "user",
    "ubuntu",
    "deploy",
    "postgres",
    "test",
    "oracle",
    "devops",
    "guest",
]


def record_login_attempt(
    db: Session,
    *,
    source_ip: str,
    username: str,
    auth_status: str = "Failed",
    event_source: str = "simulated",
    timestamp: Optional[datetime] = None,
) -> HoneypotEvent:
    """Process a single SSH login attempt through threat detection and persistence."""
    threat_level, threat_reason = evaluate_event_threat(
        db,
        source_ip=source_ip,
        username=username,
        auth_status=auth_status,
    )
    event = create_event(
        db,
        source_ip=source_ip,
        username=username,
        auth_status=auth_status,
        event_source=event_source,
        threat_level=threat_level,
        threat_reason=threat_reason,
        timestamp=timestamp,
    )
    logger.info(
        "Recorded %s SSH attempt | ip=%s user=%s status=%s threat=%s",
        event_source,
        source_ip,
        username,
        auth_status,
        threat_level,
    )
    return event


def simulate_repeated_attempts(
    db: Session,
    *,
    source_ip: str,
    username: str = "root",
    count: int = 6,
    auth_status: str = "Failed",
) -> List[HoneypotEvent]:
    """Simulate a controlled burst of repeated login attempts from one IP."""
    events: List[HoneypotEvent] = []
    base_time = get_utc_now()
    for i in range(count):
        ev = record_login_attempt(
            db,
            source_ip=source_ip,
            username=username,
            auth_status=auth_status,
            event_source="simulated",
            timestamp=base_time + timedelta(seconds=i * 2),
        )
        events.append(ev)
    return events


def generate_sample_attack_activity(
    db: Session, *, count: int = 25
) -> List[HoneypotEvent]:
    """Generate realistic mixed SSH honeypot events for demonstration."""
    events: List[HoneypotEvent] = []
    now = get_utc_now()

    for _ in range(count):
        ip = random.choice(SAMPLE_IPS)
        username = random.choice(SAMPLE_USERNAMES)
        # 85% failed, 15% simulated successful honeypot trap logins
        auth_status = "Failed" if random.random() < 0.85 else "Success"
        # Spread timestamps over the last 12 hours
        offset_minutes = random.randint(0, 720)
        ts = now - timedelta(minutes=offset_minutes)

        ev = record_login_attempt(
            db,
            source_ip=ip,
            username=username,
            auth_status=auth_status,
            event_source="simulated",
            timestamp=ts,
        )
        events.append(ev)

    return events
