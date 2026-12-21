# Mini Honeypot & Threat Monitoring System

A full-stack cybersecurity monitoring application featuring a Python/FastAPI SSH honeypot simulator, SQLite event persistence, a rule-based threat detection engine, and a dark-themed React.js SOC dashboard.

> **Security Note:** This system runs in **local simulation mode** by default. It does **not** expose a real SSH server, never executes submitted commands, and never collects or stores plaintext passwords.

---

## System Architecture

```
┌──────────────────────────┐       HTTP / JSON       ┌──────────────────────────┐
│   React.js SOC Dashboard │ ◄─────────────────────► │   FastAPI REST Backend   │
│  (Vite + Tailwind +      │   CORS (localhost:5173) │  (Simulation + API +     │
│   Recharts + Axios)      │                         │   Rate Limiter)          │
└──────────────────────────┘                         └────────────┬─────────────┘
                                                                  │
                                                                  ▼
                                                     ┌──────────────────────────┐
                                                     │  Threat Detection Engine │
                                                     │  (Configurable Rules)    │
                                                     └────────────┬─────────────┘
                                                                  │
                                                                  ▼
                                                     ┌──────────────────────────┐
                                                     │   SQLite + SQLAlchemy    │
                                                     │   (honeypot_events)      │
                                                     └──────────────────────────┘
```

## Technology Stack

- **Backend:** Python 3, FastAPI, SQLAlchemy 2, SQLite, Pydantic v2, Pytest
- **Frontend:** React 18, Vite, Tailwind CSS v4, Recharts, Axios, Lucide Icons

---

## Project Directory Structure

```
d:\Cybersec Project\
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── config.py          # Settings & configurable detection thresholds
│   │   ├── database.py        # SQLAlchemy engine, WAL mode, session management
│   │   ├── event_logger.py    # Reusable DB queries & event persistence
│   │   ├── honeypot_sim.py    # SSH login simulator & sample attack generator
│   │   ├── main.py            # FastAPI app, CORS, lifespan, error handling
│   │   ├── models.py          # HoneypotEvent ORM model & indexes
│   │   ├── rate_limiter.py    # Sliding-window rate limiter for simulation routes
│   │   ├── routes.py          # REST API endpoints
│   │   ├── schemas.py         # Pydantic request/response models
│   │   ├── threat_detector.py # Rule-based threat classification engine
│   │   └── utils.py           # UTC timestamps, IP validation, logging
│   ├── tests/
│   │   └── test_honeypot.py   # Pytest suite
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── AttackCharts.jsx
│   │   │   ├── EventInvestigation.jsx
│   │   │   ├── IPDetailModal.jsx
│   │   │   ├── LiveActivityTable.jsx
│   │   │   ├── OverviewCards.jsx
│   │   │   ├── SimulationPanel.jsx
│   │   │   ├── SuspiciousIPTable.jsx
│   │   │   └── ThreatBadge.jsx
│   │   ├── services/
│   │   │   └── api.js         # Axios API client
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
└── README.md
```

---

## Database Schema (`honeypot_events`)

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | `String(36)` (PK) | Unique UUID for the event |
| `source_ip` | `String(45)` (Indexed) | Source IPv4/IPv6 address |
| `username` | `String(128)` (Indexed) | Attempted SSH username |
| `timestamp` | `DateTime(UTC)` (Indexed) | UTC timestamp of the attempt |
| `auth_status` | `String(16)` (Indexed) | `Success` or `Failed` |
| `event_source` | `String(32)` (Indexed) | `simulated` or `external` |
| `threat_level` | `String(16)` (Indexed) | `Normal`, `Suspicious`, or `High Risk` |
| `threat_reason` | `Text` | Human-readable explanation for classification |

---

## Threat Detection Rules

Thresholds are configurable in `backend/app/config.py` (or via `.env`):

- **Repeated Login Attempts:** Flags IPs with `>= 5` attempts within `15` minutes as `Suspicious` (`>= 10` as `High Risk`).
- **Brute-Force Behaviour:** Flags IPs with `>= 4` failed attempts within `15` minutes as `Suspicious` (`>= 7` as `High Risk`).
- **Suspicious Username Activity:** Flags commonly targeted usernames (`root`, `admin`, `user`, `administrator`, `ubuntu`, `test`, `guest`, `postgres`, `oracle`, `pi`) as at least `Suspicious`.
- Every flagged event includes an explanation and explicitly notes that frequency/username indicators are heuristic and require analyst review.

---

## API Endpoints

Interactive Swagger documentation is available at `http://localhost:8000/docs`.

- `GET /api/health` — Service health check
- `POST /api/simulate` — Simulate a single SSH login attempt (rate-limited)
- `POST /api/simulate/repeated` — Simulate repeated login attempts from one IP (rate-limited)
- `POST /api/simulate/sample` — Generate realistic sample attack events (rate-limited)
- `GET /api/events` — Retrieve events with filtering (`source_ip`, `username`, `auth_status`, `threat_level`, `start_date`, `end_date`, `limit`, `offset`)
- `GET /api/stats` — Overview dashboard metrics
- `GET /api/suspicious-ips` — Aggregated suspicious and high-risk IP summaries
- `GET /api/ip/{ip_address}` — Detailed event history for a specific IP
- `GET /api/trends` — Time-series, top usernames, hourly distribution, and auth outcome breakdown

---

## Setup & Running Locally

### 1. Backend Setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

### 2. Frontend Setup

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

### 3. Running Tests

**Backend (Pytest):**
```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest tests -v
```

**Frontend (Production Build Check):**
```powershell
cd frontend
npm run build
```

---

## Screenshots

- *Overview Dashboard & Attack Activity Charts* — Displays KPI cards, attempts over time, success/failed donut chart, top targeted usernames, and hourly distribution.
- *Live Activity Monitor & Suspicious IP Monitor* — Polling-based live table and clickable IP investigation modal.

---

## Limitations & Future Improvements

- **Polling vs. Streaming:** The Live Activity Monitor uses configurable HTTP polling (default 5s) rather than WebSockets/SSE.
- **In-Memory Rate Limiter:** The simulation rate limiter is in-memory and resets on server restart; a production deployment should use Redis.
- **Future Enhancements:** GeoIP enrichment, exportable CSV/JSON incident reports, and optional read-only integration with external Cowrie/SSH honeypot logs.
