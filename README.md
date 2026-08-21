# 🌿 EcoDistrict — Autonomous Urban Zoning & Sustainable District Design Swarm

[![SDG 11](https://img.shields.io/badge/SDG%2011-Sustainable%20Cities-orange.svg)](https://sdgs.un.org/goals/goal11)
[![SDG 13](https://img.shields.io/badge/SDG%2013-Climate%20Action-green.svg)](https://sdgs.un.org/goals/goal13)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688.svg)](https://fastapi.tiangolo.com)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-336791.svg)](https://www.postgresql.org)
[![Vanilla JS](https://img.shields.io/badge/Frontend-Vanilla%20JS%20%2B%20HTML5%2FCSS3-F7DF1E.svg)](https://developer.mozilla.org)

**Problem Statement Code:** `SDGGAIP011`  
**SDG Alignment:**  
* **SDG 11:** Sustainable Cities and Communities (Target 11.3 — Inclusive and Sustainable Urbanization)
* **SDG 13:** Climate Action (Target 13.2 — Integrate Climate Change Measures into National Policies and Planning)

---

## 🏙️ 1. Project Overview

**EcoDistrict** is an autonomous multi-agent urban planning and sustainable district design platform. The system ingests municipal building codes, statutory zoning laws, demographic parameters, transit accessibility guidelines, and climate targets.

Through a coordinated pipeline of simulated specialist agents, EcoDistrict synthesizes legally compliant zoning policies, balanced 2D spatial layouts, socio-economic equity metrics, carbon-reduction trajectories, and automated **Human-in-the-Loop (HITL)** governance checks.

---

## 🤖 2. Specialist Multi-Agent Swarm Architecture

The core swarm consists of four autonomous specialist agents and an automated Human Review Gate:

```
                  ┌───────────────────────────────┐
                  │    User Scenario Proposal     │
                  │ (Pop, Area, Targets, Heights) │
                  └──────────────┬────────────────┘
                                 │
                                 ▼
                  ┌───────────────────────────────┐
                  │   1. Policy & Legal Agent     │
                  │ Checks Bylaws & Height Limits │
                  └──────────────┬────────────────┘
                                 │
                                 ▼
                  ┌───────────────────────────────┐
                  │   2. Spatial Layout Agent     │
                  │ Generates 2D Parcel Allotment │
                  └──────────────┬────────────────┘
                                 │
                                 ▼
                  ┌───────────────────────────────┐
                  │   3. Socio-Economic Agent     │
                  │ Affordability, Transit, Jobs  │
                  └──────────────┬────────────────┘
                                 │
                                 ▼
                  ┌───────────────────────────────┐
                  │ 4. Environmental Impact Agent │
                  │ Carbon Footprint & Heat Risk  │
                  └──────────────┬────────────────┘
                                 │
                                 ▼
                  ┌───────────────────────────────┐
                  │   5. Human Review Gate (HITL) │
                  │ Evaluates Variance & Safety   │
                  └──────────────┬────────────────┘
                                 │
                                 ▼
                  ┌───────────────────────────────┐
                  │   PostgreSQL / Live UI Sync   │
                  └───────────────────────────────┘
```

1. **Policy & Legal Agent:** Parses statutory municipal codes, validates building height envelopes, verifies inclusionary housing quotas, and flags regulatory non-compliance.
2. **Spatial Layout Agent:** Generates parcel land-use allocations (Green Canopy, Residential, Commercial, Transit, Civic) and computes neighborhood density scores.
3. **Socio-Economic Agent:** Evaluates housing affordability index, 500m transit proximity, local commerce stimulation, and job creation indices.
4. **Environmental Impact Agent:** Calculates per-capita baseline carbon emissions, proposed carbon abatement trajectories, micro-climate urban heat island risk, and renewable microgrid potential.
5. **Human Review Gate (HITL):** Automatically routes high-density variances or non-compliant proposals to certified municipal planners for review and approval.

---

## 🛠️ 3. Technology Stack

* **Frontend:** Vanilla HTML5, CSS3 (Modern dark-mode glassmorphic design system), Vanilla JavaScript (Modular ES6 architecture)
* **GIS Mapping:** [Leaflet.js](https://leafletjs.com/) (Interactive spatial zoning polygons and facility markers)
* **Data Visualization:** [Chart.js](https://www.chartjs.org/) (Carbon trajectory line charts, Sustainability radar charts, sector emissions bar charts, and agent doughnut charts)
* **Backend:** Python 3.11+, [FastAPI](https://fastapi.tiangolo.com/), [SQLAlchemy ORM](https://www.sqlalchemy.org/), [Pydantic v2](https://docs.pydantic.dev/), [Uvicorn](https://www.uvicorn.org/)
* **Database:** [PostgreSQL](https://www.postgresql.org/) (with relational schema in `sql/init.sql` and automatic SQLite fallback for zero-config offline runs)

---

## 📁 4. Project Structure

```
ecodistrict/
│
├── backend/
│   ├── main.py            # FastAPI entrypoint, REST routers, CORS & static file mounting
│   ├── database.py        # SQLAlchemy engine, session maker & connection fallback
│   ├── models.py          # SQLAlchemy models (9 tables)
│   ├── schemas.py         # Pydantic request/response schemas
│   ├── crud.py            # Database CRUD operations
│   ├── agents.py          # Deterministic multi-agent simulation engine
│   ├── seed.py            # Database seeder with Green Valley District demo data
│   ├── config.py          # Environment settings
│   └── requirements.txt   # Python backend dependencies
│
├── frontend/
│   ├── index.html         # Single-page command center UI
│   ├── style.css          # Master dark glassmorphic stylesheet
│   └── app.js             # Vanilla JS state manager, API client, Leaflet map & Chart.js
│
├── sql/
│   └── init.sql           # PostgreSQL DDL schema and initial seed data
│
├── .env.example           # Environment template
├── README.md              # Project documentation
└── run.bat                # Windows startup batch script
```

---

## 🗄️ 5. PostgreSQL Database Schema

The system persists data across 9 relational tables:

1. `projects`: High-level urban planning initiatives.
2. `scenarios`: District configurations, targets, and computed swarm performance scores.
3. `zoning_rules`: Statutory municipal bylaws, thresholds, and violation severities.
4. `agent_runs`: Audit records of individual agent executions.
5. `compliance_results`: Individual bylaw verification results (PASS / WARNING / FAIL).
6. `environmental_results`: Baseline vs proposed carbon, green space ratio, and heat risk.
7. `socioeconomic_results`: Affordability, transit access, and local business impact.
8. `review_requests`: Human-in-the-loop proposals requiring planner authorization.
9. `system_logs`: Real-time timestamped audit trail of all agent actions.

---

## 🚀 6. Quickstart & Installation

### Prerequisites
* Python 3.11+ installed
* PostgreSQL (Optional — if not running, SQLite fallback activates automatically)

### Step 1: PostgreSQL Setup (Optional)
If using PostgreSQL, create the database and run the initialization script:
```sql
CREATE DATABASE ecodistrict;
```
Import the schema:
```bash
psql -U postgres -d ecodistrict -f sql/init.sql
```

### Step 2: Configure Environment
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Update `DATABASE_URL` with your PostgreSQL credentials if applicable.

### Step 3: Install Backend Dependencies
```bash
cd backend
python -m pip install -r requirements.txt
```

### Step 4: Run the Application
You can run the Windows batch file:
```bash
run.bat
```
Or start FastAPI with Uvicorn directly:
```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

### Step 5: Access the Web App
* **Web Command Center:** [http://127.0.0.1:8000](http://127.0.0.1:8000)
* **Interactive Swagger API Docs:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
* **ReDoc API Documentation:** [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

## 🧭 7. Hackathon Demonstration Flow

Follow this step-by-step walkthrough during a hackathon evaluation:

1. **Dashboard Overview:** Open `http://127.0.0.1:8000`. Observe the 5 real-time KPI cards (Carbon Reduction, Legal Compliance, Affordable Housing, Green Space, Transit Accessibility), the 3 Chart.js graphs, and the interactive Leaflet GIS zoning map.
2. **Configure Scenario in District Planner:** Navigate to **District Planner**. Click the **"Metro Transit Hub"** preset or customize parameters (e.g., Population: 85,000, Area: 10 km², Height: 18 floors).
3. **Launch Multi-Agent Swarm:** Click **"Generate District Plan (Launch Swarm)"**. Watch the 5-stage pipeline animation as Policy, Spatial, Socio-Economic, Environmental, and HITL gate agents execute sequentially.
4. **Inspect Policy & Compliance:** Open the **Policy & Compliance** tab. Review the 94% compliance gauge and the detailed table auditing each municipal bylaw.
5. **Analyze Environmental Impact:** Open the **Sustainability** tab. Review the annual carbon abatement (-24.8%), sector emissions chart, and micro-climate heat island index.
6. **Evaluate Socio-Economic Equity:** Open **Socio-Economic Impact**. Review the 15-minute city radius index and commercial growth projection (+14%).
7. **Human-in-the-Loop Review:** Navigate to **Human Review**. Locate the pending proposal flagged by the safety gate. Enter planner notes and click **"Approve"** (or "Request Changes"). Notice the status badge dynamically update to `APPROVED`.
8. **System Audit Logs:** Open **System Logs**. Filter by agent (e.g. *Policy & Legal Agent*) or status to view the complete audit trail.

---

## ⚖️ 8. Disclaimer / Demo Mode Notice
* This software is a prototype demonstration platform for academic and hackathon review.
* Multi-agent reasoning outputs and GIS data are simulated demonstration models and do not constitute certified statutory urban planning or legal advice.

---

## 📄 9. License
MIT License. Built for SDG 11 & SDG 13 Sustainable Innovation.
