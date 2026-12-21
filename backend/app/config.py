"""Application configuration and threat detection thresholds."""

from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Centralized configuration for the Mini Honeypot & Threat Monitoring System."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Mini Honeypot & Threat Monitoring System"
    app_version: str = "1.0.0"
    debug: bool = False

    # Database
    database_url: str = "sqlite:///./honeypot.db"

    # CORS - restrict to required frontend origin(s)
    cors_origins: List[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    # Rate limiting for simulation endpoints (requests per window per client)
    rate_limit_requests: int = 30
    rate_limit_window_seconds: int = 60

    # Threat Detection Thresholds (configurable)
    detection_window_minutes: int = 15
    repeated_attempt_threshold: int = 5
    brute_force_failed_threshold: int = 4
    high_risk_attempt_threshold: int = 10
    high_risk_failed_threshold: int = 7

    # Commonly targeted usernames
    suspicious_usernames: List[str] = [
        "root",
        "admin",
        "user",
        "administrator",
        "ubuntu",
        "test",
        "guest",
        "postgres",
        "oracle",
        "pi",
    ]


settings = Settings()
