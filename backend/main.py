import os
import datetime
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from backend.config import settings
from backend.database import get_db, engine, Base
from backend.models import Project, Scenario, ZoningRule
from backend.schemas import (
    ProjectCreate, ProjectResponse,
    ScenarioCreate, ScenarioUpdate, ScenarioResponse,
    ZoningRuleCreate, ZoningRuleResponse,
    ComplianceOverviewResponse,
    EnvironmentalResultResponse,
    SocioeconomicResultResponse,
    ReviewRequestResponse, ReviewActionRequest,
    SystemLogResponse,
    AgentOverviewResponse,
    DashboardResponse
)
from backend import crud, agents
from backend.seed import seed_database

# Create DB tables and seed if necessary on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Autonomous Multi-Agent Urban Zoning & Sustainable District Design Swarm (SDG 11 & SDG 13)",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS for local development and web clients
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    try:
        db = next(get_db())
        seed_database(db)
    except Exception as e:
        print(f"Startup seed notice: {e}")

# ==============================================================================
# Health Check Endpoint
# ==============================================================================
@app.get("/api/health", tags=["Health"])
def get_health():
    """
    Health check endpoint returning system status and SDG alignments.
    """
    return {
        "status": "online",
        "service": "EcoDistrict Autonomous Swarm API",
        "sdg_alignment": [
            {"code": "SDG 11", "target": "11.3", "title": "Sustainable Cities and Communities"},
            {"code": "SDG 13", "target": "13.2", "title": "Climate Action"}
        ],
        "timestamp": datetime.datetime.utcnow().isoformat()
    }


# ==============================================================================
# Dashboard Aggregate Endpoint
# ==============================================================================
@app.get("/api/dashboard", response_model=DashboardResponse, tags=["Dashboard"])
def get_dashboard(scenario_id: Optional[int] = None, db: Session = Depends(get_db)):
    """
    Returns aggregated KPI metrics, Chart.js dataset formats, active scenario,
    and review counters for the main command center dashboard.
    """
    data = crud.get_dashboard_data(db, scenario_id)
    return data


# ==============================================================================
# Projects Endpoints
# ==============================================================================
@app.get("/api/projects", response_model=List[ProjectResponse], tags=["Projects"])
def list_projects(db: Session = Depends(get_db)):
    """
    Retrieve all urban planning projects.
    """
    return crud.get_projects(db)

@app.post("/api/projects", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED, tags=["Projects"])
def create_new_project(project: ProjectCreate, db: Session = Depends(get_db)):
    """
    Create a new urban planning project container.
    """
    return crud.create_project(db, project)


# ==============================================================================
# Scenarios Endpoints
# ==============================================================================
@app.get("/api/scenarios", response_model=List[ScenarioResponse], tags=["Scenarios"])
def list_scenarios(db: Session = Depends(get_db)):
    """
    List all generated or draft district planning scenarios.
    """
    return crud.get_scenarios(db)

@app.post("/api/scenarios", response_model=ScenarioResponse, status_code=status.HTTP_201_CREATED, tags=["Scenarios"])
def create_scenario_plan(scenario_in: ScenarioCreate, db: Session = Depends(get_db)):
    """
    Create a new district scenario draft before running multi-agent synthesis.
    """
    return crud.create_scenario(db, scenario_in)

@app.get("/api/scenarios/{scenario_id}", response_model=ScenarioResponse, tags=["Scenarios"])
def get_scenario_by_id(scenario_id: int, db: Session = Depends(get_db)):
    """
    Get detailed properties of a specific scenario.
    """
    scenario = crud.get_scenario(db, scenario_id)
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")
    return scenario


# ==============================================================================
# Multi-Agent Swarm Generation Endpoint
# ==============================================================================
@app.post("/api/scenarios/{scenario_id}/generate", tags=["Multi-Agent Swarm"])
def generate_district_plan(scenario_id: int, db: Session = Depends(get_db)):
    """
    Executes the autonomous specialist agent swarm:
    1. Policy & Legal Agent
    2. Spatial Layout Agent
    3. Socio-Economic Agent
    4. Environmental Impact Agent
    5. Human Review Gate Evaluation
    """
    try:
        result = agents.execute_agent_swarm(db, scenario_id)
        return {
            "success": True,
            "message": f"Multi-agent synthesis completed for scenario #{scenario_id}.",
            "data": result
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent simulation failed: {str(e)}")


# ==============================================================================
# Agent Swarm Status Endpoint
# ==============================================================================
@app.get("/api/agents", response_model=AgentOverviewResponse, tags=["Multi-Agent Swarm"])
def get_agent_status(db: Session = Depends(get_db)):
    """
    Returns live execution status, metrics, and activity counts for the 4 specialist agents.
    """
    return crud.get_agent_overview(db)


# ==============================================================================
# Compliance & Legal Endpoints
# ==============================================================================
@app.get("/api/compliance/{scenario_id}", response_model=ComplianceOverviewResponse, tags=["Policy & Compliance"])
def get_compliance_for_scenario(scenario_id: int, db: Session = Depends(get_db)):
    """
    Get the statutory zoning compliance evaluation and category breakdown for a scenario.
    """
    result = crud.get_compliance_results(db, scenario_id)
    if not result:
        raise HTTPException(status_code=404, detail="Scenario or compliance results not found")
    return result

@app.get("/api/rules", response_model=List[ZoningRuleResponse], tags=["Policy & Compliance"])
def get_zoning_rules(db: Session = Depends(get_db)):
    """
    List all active municipal zoning bylaws and regulatory constraints.
    """
    return crud.get_zoning_rules(db)

@app.post("/api/rules", response_model=ZoningRuleResponse, status_code=status.HTTP_201_CREATED, tags=["Policy & Compliance"])
def create_new_rule(rule: ZoningRuleCreate, db: Session = Depends(get_db)):
    """
    Add a new statutory zoning rule into the knowledge base.
    """
    return crud.create_zoning_rule(db, rule)


# ==============================================================================
# Sustainability & Environmental Endpoints
# ==============================================================================
@app.get("/api/sustainability/{scenario_id}", response_model=EnvironmentalResultResponse, tags=["Sustainability"])
def get_sustainability_for_scenario(scenario_id: int, db: Session = Depends(get_db)):
    """
    Retrieve carbon footprint, abatement metrics, heat island risk, and renewable potential.
    """
    res = crud.get_environmental_result(db, scenario_id)
    if not res:
        raise HTTPException(status_code=404, detail="Environmental results not found for scenario")
    return res


# ==============================================================================
# Socio-Economic Endpoints
# ==============================================================================
@app.get("/api/socio-economic/{scenario_id}", response_model=SocioeconomicResultResponse, tags=["Socio-Economic"])
def get_socioeconomic_for_scenario(scenario_id: int, db: Session = Depends(get_db)):
    """
    Retrieve housing affordability, transit access, business growth, and job creation indices.
    """
    res = crud.get_socioeconomic_result(db, scenario_id)
    if not res:
        raise HTTPException(status_code=404, detail="Socio-economic results not found for scenario")
    return res


# ==============================================================================
# Human-in-the-Loop Review Endpoints
# ==============================================================================
@app.get("/api/reviews", response_model=List[ReviewRequestResponse], tags=["Human Review"])
def list_review_proposals(db: Session = Depends(get_db)):
    """
    List all scenarios requiring human-in-the-loop review or planner authorization.
    """
    return crud.get_reviews(db)

@app.post("/api/reviews/{scenario_id}/approve", response_model=ReviewRequestResponse, tags=["Human Review"])
def approve_proposal(scenario_id: int, req: Optional[ReviewActionRequest] = None, db: Session = Depends(get_db)):
    """
    Municipal planner approves the proposed zoning plan.
    """
    comment = req.reviewer_comment if req else "Approved by municipal planning authority."
    review = crud.process_review_action(db, scenario_id, "APPROVED", comment)
    if not review:
        raise HTTPException(status_code=404, detail="Scenario not found")
    # Return formatted response
    reviews = crud.get_reviews(db)
    for r in reviews:
        if r["scenario_id"] == scenario_id:
            return r
    return review

@app.post("/api/reviews/{scenario_id}/reject", response_model=ReviewRequestResponse, tags=["Human Review"])
def reject_proposal(scenario_id: int, req: Optional[ReviewActionRequest] = None, db: Session = Depends(get_db)):
    """
    Municipal planner rejects the proposed zoning plan.
    """
    comment = req.reviewer_comment if req else "Rejected due to statutory or density policy non-compliance."
    review = crud.process_review_action(db, scenario_id, "REJECTED", comment)
    if not review:
        raise HTTPException(status_code=404, detail="Scenario not found")
    reviews = crud.get_reviews(db)
    for r in reviews:
        if r["scenario_id"] == scenario_id:
            return r
    return review

@app.post("/api/reviews/{scenario_id}/revision", response_model=ReviewRequestResponse, tags=["Human Review"])
def request_revision(scenario_id: int, req: Optional[ReviewActionRequest] = None, db: Session = Depends(get_db)):
    """
    Municipal planner requests revisions from the multi-agent swarm.
    """
    comment = req.reviewer_comment if req else "Revision requested: adjust density and affordable housing buffer."
    review = crud.process_review_action(db, scenario_id, "REVISION_REQUIRED", comment)
    if not review:
        raise HTTPException(status_code=404, detail="Scenario not found")
    reviews = crud.get_reviews(db)
    for r in reviews:
        if r["scenario_id"] == scenario_id:
            return r
    return review


# ==============================================================================
# System Logs Endpoints
# ==============================================================================
@app.get("/api/logs", response_model=List[SystemLogResponse], tags=["System Logs"])
def list_system_logs(
    agent: Optional[str] = Query("All"),
    status_filter: Optional[str] = Query("All", alias="status"),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """
    Retrieve real-time audit trail and execution logs for the multi-agent swarm.
    """
    return crud.get_logs(db, agent_name=agent, status=status_filter, limit=limit)


# ==============================================================================
# Static Frontend Serving
# ==============================================================================
# Resolve frontend folder path
frontend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
if os.path.exists(frontend_path):
    # Mount static assets at /static
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")

    @app.get("/style.css", include_in_schema=False)
    def serve_style_css():
        return FileResponse(os.path.join(frontend_path, "style.css"), media_type="text/css")

    @app.get("/app.js", include_in_schema=False)
    def serve_app_js():
        return FileResponse(os.path.join(frontend_path, "app.js"), media_type="application/javascript")

    @app.get("/", include_in_schema=False)
    def serve_frontend_index():
        return FileResponse(os.path.join(frontend_path, "index.html"), media_type="text/html")
