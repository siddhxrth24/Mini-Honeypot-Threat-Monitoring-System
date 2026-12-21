"""Pydantic schemas for request validation and API responses."""

from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, Field, field_validator

from app.utils import is_valid_ip


AuthStatus = Literal["Success", "Failed"]
EventSource = Literal["simulated", "external"]
ThreatLevel = Literal["Normal", "Suspicious", "High Risk"]


class LoginAttemptRequest(BaseModel):
    """Payload for simulating or recording an SSH login attempt.

    Note: Passwords or plaintext credentials are intentionally NOT accepted or stored.
    """

    source_ip: str = Field(..., min_length=3, max_length=45, description="Source IPv4/IPv6 address")
    username: str = Field(..., min_length=1, max_length=128, description="Attempted SSH username")
    auth_status: AuthStatus = Field(default="Failed", description="Authentication outcome")
    event_source: EventSource = Field(
        default="simulated", description="Origin of the event (simulated or external)"
    )

    @field_validator("source_ip")
    @classmethod
    def validate_ip(cls, value: str) -> str:
        cleaned = value.strip()
        if not is_valid_ip(cleaned):
            raise ValueError("Invalid IPv4 or IPv6 address")
        return cleaned

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Username cannot be empty")
        return cleaned


class RepeatedAttemptRequest(BaseModel):
    """Payload for simulating repeated login attempts from a single IP."""

    source_ip: str = Field(..., min_length=3, max_length=45)
    username: str = Field(default="root", min_length=1, max_length=128)
    count: int = Field(default=6, ge=1, le=50, description="Number of attempts to simulate")
    auth_status: AuthStatus = Field(default="Failed")

    @field_validator("source_ip")
    @classmethod
    def validate_ip(cls, value: str) -> str:
        cleaned = value.strip()
        if not is_valid_ip(cleaned):
            raise ValueError("Invalid IPv4 or IPv6 address")
        return cleaned


class SampleAttackRequest(BaseModel):
    """Payload for generating realistic sample attack activity."""

    count: int = Field(default=25, ge=1, le=100, description="Number of sample events to generate")


class EventResponse(BaseModel):
    """Serialized honeypot event."""

    id: str
    source_ip: str
    username: str
    timestamp: datetime
    auth_status: str
    event_source: str
    threat_level: str
    threat_reason: str

    model_config = {"from_attributes": True}


class EventListResponse(BaseModel):
    """Paginated/filtered list of honeypot events."""

    total: int
    events: List[EventResponse]


class StatsResponse(BaseModel):
    """Overview statistics for the dashboard."""

    total_attempts: int
    unique_ips: int
    failed_attempts: int
    success_attempts: int
    suspicious_ips_count: int
    high_risk_count: int


class SuspiciousIPSummary(BaseModel):
    """Aggregated threat summary for a suspicious or high-risk IP."""

    source_ip: str
    total_attempts: int
    failed_attempts: int
    first_observed: datetime
    last_observed: datetime
    threat_level: ThreatLevel
    reason: str


class TimeSeriesPoint(BaseModel):
    """Single data point for time-series charts."""

    label: str
    total: int
    failed: int
    success: int


class UsernameCount(BaseModel):
    """Aggregated attempt count per username."""

    username: str
    count: int


class HourlyDistribution(BaseModel):
    """Login activity distribution by hour of day (UTC)."""

    hour: str
    count: int


class TrendsResponse(BaseModel):
    """Aggregated trends for dashboard visualizations."""

    attempts_over_time: List[TimeSeriesPoint]
    top_usernames: List[UsernameCount]
    hourly_distribution: List[HourlyDistribution]
    auth_breakdown: dict[str, int]


class IPActivityResponse(BaseModel):
    """Detailed activity history and threat assessment for a single IP."""

    source_ip: str
    total_attempts: int
    failed_attempts: int
    success_attempts: int
    first_observed: Optional[datetime]
    last_observed: Optional[datetime]
    threat_level: ThreatLevel
    reason: str
    events: List[EventResponse]
