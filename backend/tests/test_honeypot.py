"""Backend test suite for the Mini Honeypot & Threat Monitoring System."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.rate_limiter import simulation_rate_limiter


@pytest.fixture()
def client():
    """Provide a TestClient backed by an isolated in-memory SQLite database."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    # Reset rate limiter buckets between tests
    simulation_rate_limiter._buckets.clear()

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


def test_health_check(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_simulate_single_login_and_persistence(client):
    payload = {
        "source_ip": "192.0.2.10",
        "username": "alice",
        "auth_status": "Failed",
        "event_source": "simulated",
    }
    resp = client.post("/api/simulate", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert data["source_ip"] == "192.0.2.10"
    assert data["username"] == "alice"
    assert data["threat_level"] == "Normal"

    list_resp = client.get("/api/events")
    assert list_resp.status_code == 200
    assert list_resp.json()["total"] == 1


def test_suspicious_username_detection(client):
    resp = client.post(
        "/api/simulate",
        json={"source_ip": "198.51.100.5", "username": "root", "auth_status": "Failed"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["threat_level"] == "Suspicious"
    assert "root" in data["threat_reason"]


def test_repeated_failed_login_and_high_risk_detection(client):
    resp = client.post(
        "/api/simulate/repeated",
        json={
            "source_ip": "203.0.113.55",
            "username": "deploy",
            "count": 8,
            "auth_status": "Failed",
        },
    )
    assert resp.status_code == 201
    events = resp.json()
    assert len(events) == 8
    # Later events in the burst should be classified as High Risk
    assert events[-1]["threat_level"] == "High Risk"

    susp_resp = client.get("/api/suspicious-ips")
    assert susp_resp.status_code == 200
    ips = [item["source_ip"] for item in susp_resp.json()]
    assert "203.0.113.55" in ips


def test_event_filtering_and_ip_activity(client):
    client.post(
        "/api/simulate",
        json={"source_ip": "10.0.0.1", "username": "bob", "auth_status": "Success"},
    )
    client.post(
        "/api/simulate",
        json={"source_ip": "10.0.0.2", "username": "admin", "auth_status": "Failed"},
    )

    filtered = client.get("/api/events?auth_status=Success&username=bob")
    assert filtered.status_code == 200
    assert filtered.json()["total"] == 1
    assert filtered.json()["events"][0]["source_ip"] == "10.0.0.1"

    ip_resp = client.get("/api/ip/10.0.0.2")
    assert ip_resp.status_code == 200
    assert ip_resp.json()["failed_attempts"] == 1
    assert ip_resp.json()["threat_level"] == "Suspicious"


def test_invalid_ip_rejected(client):
    resp = client.post(
        "/api/simulate",
        json={"source_ip": "not-an-ip", "username": "root", "auth_status": "Failed"},
    )
    assert resp.status_code == 422
