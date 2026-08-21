import datetime
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import desc
from backend.models import (
    Project, Scenario, ZoningRule, AgentRun,
    ComplianceResult, EnvironmentalResult, SocioeconomicResult,
    ReviewRequest, SystemLog
)
from backend.schemas import ScenarioCreate, ScenarioUpdate, ProjectCreate, ZoningRuleCreate

# --- Project CRUD ---
def get_projects(db: Session) -> List[Project]:
    return db.query(Project).order_by(Project.id.asc()).all()

def get_project(db: Session, project_id: int) -> Optional[Project]:
    return db.query(Project).filter(Project.id == project_id).first()

def create_project(db: Session, project: ProjectCreate) -> Project:
    db_project = Project(name=project.name, description=project.description)
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project


# --- Scenario CRUD ---
def get_scenarios(db: Session) -> List[Scenario]:
    return db.query(Scenario).order_by(desc(Scenario.created_at)).all()

def get_scenario(db: Session, scenario_id: int) -> Optional[Scenario]:
    return db.query(Scenario).filter(Scenario.id == scenario_id).first()

def create_scenario(db: Session, scenario_in: ScenarioCreate) -> Scenario:
    # Check if project exists, else create default
    project = db.query(Project).first()
    project_id = project.id if project else 1

    db_scenario = Scenario(
        project_id=scenario_in.project_id or project_id,
        scenario_name=scenario_in.scenario_name,
        population=scenario_in.population,
        district_area=scenario_in.district_area,
        housing_target=scenario_in.housing_target,
        green_space_target=scenario_in.green_space_target,
        carbon_target=scenario_in.carbon_target,
        transit_target=scenario_in.transit_target,
        building_height=scenario_in.building_height,
        zoning_type=scenario_in.zoning_type,
        status="DRAFT"
    )
    db.add(db_scenario)
    db.commit()
    db.refresh(db_scenario)

    # Add log
    db.add(SystemLog(
        scenario_id=db_scenario.id,
        agent_name="System",
        action="Created new scenario draft",
        result=f"Initialized scenario '{db_scenario.scenario_name}' with {db_scenario.population:,} pop / {db_scenario.district_area} km².",
        status="INFO",
        timestamp=datetime.datetime.utcnow()
    ))
    db.commit()

    return db_scenario

def update_scenario(db: Session, scenario_id: int, updates: ScenarioUpdate) -> Optional[Scenario]:
    scenario = get_scenario(db, scenario_id)
    if not scenario:
        return None
    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(scenario, field, value)
    db.commit()
    db.refresh(scenario)
    return scenario


# --- Zoning Rule CRUD ---
def get_zoning_rules(db: Session) -> List[ZoningRule]:
    return db.query(ZoningRule).order_by(ZoningRule.id.asc()).all()

def create_zoning_rule(db: Session, rule_in: ZoningRuleCreate) -> ZoningRule:
    db_rule = ZoningRule(
        rule_name=rule_in.rule_name,
        category=rule_in.category,
        requirement=rule_in.requirement,
        threshold=rule_in.threshold,
        severity=rule_in.severity
    )
    db.add(db_rule)
    db.commit()
    db.refresh(db_rule)
    return db_rule


# --- Compliance CRUD ---
def get_compliance_results(db: Session, scenario_id: int) -> Optional[Dict[str, Any]]:
    scenario = get_scenario(db, scenario_id)
    if not scenario:
        return None

    results = db.query(ComplianceResult).filter(ComplianceResult.scenario_id == scenario_id).all()
    rules_dict = {r.id: r for r in db.query(ZoningRule).all()}

    formatted = []
    categories: Dict[str, str] = {
        "Building Height": "PASS",
        "Green Space": "PASS",
        "Affordable Housing": "PASS",
        "Residential Density": "PASS",
        "Transit Access": "PASS",
        "Zoning Compatibility": "PASS"
    }

    for res in results:
        rule = rules_dict.get(res.rule_id)
        cat = rule.category if rule else "Zoning"
        if res.status == "FAIL":
            categories[cat] = "FAIL"
        elif res.status == "WARNING" and categories.get(cat) != "FAIL":
            categories[cat] = "WARNING"

        formatted.append({
            "id": res.id,
            "scenario_id": res.scenario_id,
            "rule_id": res.rule_id,
            "rule_name": rule.rule_name if rule else f"Rule #{res.rule_id}",
            "category": cat,
            "requirement": rule.requirement if rule else "",
            "threshold": rule.threshold if rule else 0.0,
            "current_value": res.current_value,
            "status": res.status,
            "message": res.message
        })

    return {
        "scenario_id": scenario.id,
        "scenario_name": scenario.scenario_name,
        "overall_score": scenario.compliance_score,
        "status": scenario.status,
        "categories": categories,
        "results": formatted
    }


# --- Environmental / Sustainability CRUD ---
def get_environmental_result(db: Session, scenario_id: int) -> Optional[EnvironmentalResult]:
    return db.query(EnvironmentalResult).filter(EnvironmentalResult.scenario_id == scenario_id).first()


# --- Socioeconomic CRUD ---
def get_socioeconomic_result(db: Session, scenario_id: int) -> Optional[SocioeconomicResult]:
    return db.query(SocioeconomicResult).filter(SocioeconomicResult.scenario_id == scenario_id).first()


# --- Review Requests CRUD ---
def get_reviews(db: Session) -> List[Dict[str, Any]]:
    reviews = db.query(ReviewRequest).order_by(desc(ReviewRequest.created_at)).all()
    output = []
    for r in reviews:
        scenario = r.scenario
        density = (scenario.population / scenario.district_area) if scenario and scenario.district_area > 0 else 0
        output.append({
            "id": r.id,
            "scenario_id": r.scenario_id,
            "scenario_name": scenario.scenario_name if scenario else f"Scenario #{r.scenario_id}",
            "population": scenario.population if scenario else 0,
            "density": round(density, 1),
            "green_space": scenario.green_space_score if scenario else 0.0,
            "compliance_score": scenario.compliance_score if scenario else 0.0,
            "carbon_reduction": scenario.carbon_reduction if scenario else 0.0,
            "risk_level": r.risk_level,
            "status": r.status,
            "reviewer_comment": r.reviewer_comment,
            "created_at": r.created_at,
            "reviewed_at": r.reviewed_at
        })
    return output

def process_review_action(db: Session, scenario_id: int, new_status: str, comment: Optional[str] = None) -> Optional[ReviewRequest]:
    scenario = get_scenario(db, scenario_id)
    if not scenario:
        return None

    review = db.query(ReviewRequest).filter(ReviewRequest.scenario_id == scenario_id).first()
    if not review:
        review = ReviewRequest(scenario_id=scenario_id, status=new_status, created_at=datetime.datetime.utcnow())
        db.add(review)

    review.status = new_status
    if comment:
        review.reviewer_comment = comment
    review.reviewed_at = datetime.datetime.utcnow()

    # Update scenario status as well
    scenario.status = new_status
    db.commit()

    # Add audit log
    db.add(SystemLog(
        scenario_id=scenario.id,
        agent_name="Human Reviewer (Planner)",
        action=f"Changed review state to {new_status}",
        result=comment or f"Proposal marked as {new_status} by municipal planner.",
        status="COMPLETED" if new_status == "APPROVED" else ("WARNING" if new_status == "REVISION_REQUIRED" else "ERROR"),
        timestamp=datetime.datetime.utcnow()
    ))
    db.commit()
    db.refresh(review)
    return review


# --- System Logs CRUD ---
def get_logs(db: Session, agent_name: Optional[str] = None, status: Optional[str] = None, limit: int = 100) -> List[SystemLog]:
    query = db.query(SystemLog)
    if agent_name and agent_name != "All":
        query = query.filter(SystemLog.agent_name.ilike(f"%{agent_name}%"))
    if status and status != "All":
        query = query.filter(SystemLog.status == status)
    return query.order_by(desc(SystemLog.timestamp)).limit(limit).all()


# --- Agent Overview CRUD ---
def get_agent_overview(db: Session) -> Dict[str, Any]:
    # Calculate counts and latest actions per agent
    agents_meta = [
        {"name": "Policy & Legal Agent", "role": "Regulatory & Municipal Bylaw Compliance"},
        {"name": "Spatial Layout Agent", "role": "2D Land Allocation & Density Synthesis"},
        {"name": "Socio-Economic Agent", "role": "Affordability, Equity & Commerce Modeling"},
        {"name": "Environmental Impact Agent", "role": "Carbon Accounting & Micro-climate Analytics"}
    ]

    agents_data = []
    for meta in agents_meta:
        last_run = db.query(AgentRun).filter(AgentRun.agent_name.ilike(f"%{meta['name']}%")).order_by(desc(AgentRun.started_at)).first()
        count = db.query(AgentRun).filter(AgentRun.agent_name.ilike(f"%{meta['name']}%")).count()
        last_log = db.query(SystemLog).filter(SystemLog.agent_name.ilike(f"%{meta['name']}%")).order_by(desc(SystemLog.timestamp)).first()

        status = last_run.status if last_run else "IDLE"
        
        # Dynamic sample metrics based on role
        if "Policy" in meta["name"]:
            metrics = {"rules_checked": 6, "compliance_rate": "94.0%", "violations_prevented": 3}
        elif "Spatial" in meta["name"]:
            metrics = {"density_score": "92/100", "green_canopy": "38%", "parcels_optimized": 142}
        elif "Socio" in meta["name"]:
            metrics = {"affordability_index": "31%", "transit_reach": "82%", "commerce_boost": "+14%"}
        else:
            metrics = {"carbon_abated": "24.8%", "heat_risk": "Low", "renewable_potential": "72%"}

        agents_data.append({
            "agent_name": meta["name"],
            "role": meta["role"],
            "status": status,
            "activity_count": count,
            "last_action": last_log.action if last_log else "Standing by in swarm runtime",
            "metrics": metrics
        })

    total_runs = db.query(AgentRun).count()

    return {
        "agents": agents_data,
        "pipeline_state": "ACTIVE",
        "total_runs": total_runs
    }


# --- Dashboard Aggregation ---
def get_dashboard_data(db: Session, scenario_id: Optional[int] = None) -> Dict[str, Any]:
    if scenario_id:
        scenario = get_scenario(db, scenario_id)
    else:
        # Get latest scenario or first one
        scenario = db.query(Scenario).order_by(desc(Scenario.created_at)).first()

    if not scenario:
        # Fallback defaults
        kpis = {
            "carbon_reduction": 24.8,
            "legal_compliance": 94.0,
            "affordable_housing": 31.0,
            "green_space": 38.0,
            "transit_accessibility": 82.0
        }
    else:
        kpis = {
            "carbon_reduction": scenario.carbon_reduction,
            "legal_compliance": scenario.compliance_score,
            "affordable_housing": scenario.affordability_score or scenario.housing_target,
            "green_space": scenario.green_space_score or scenario.green_space_target,
            "transit_accessibility": scenario.transit_score or scenario.transit_target
        }

    # Chart 1: Carbon Reduction Comparison (Baseline vs Proposed by sector or milestone)
    carbon_chart = {
        "labels": ["Baseline", "Year 1 (Zoning)", "Year 3 (Infra)", "Year 5 (Full Swarm)", "Target 2030"],
        "baseline": [12500, 12200, 11800, 11500, 11000],
        "proposed": [12500, 10800, 9900, 9400, 8200]
    }

    # Chart 2: Sustainability Radar
    sustainability_radar = {
        "labels": ["Carbon Abatement", "Green Space", "Transit Reach", "Housing Equity", "Renewable Energy"],
        "proposed": [
            kpis["carbon_reduction"] * 3.5, # normalized approx out of 100
            kpis["green_space"] * 2.2,
            kpis["transit_accessibility"],
            kpis["affordable_housing"] * 2.5,
            74.0
        ],
        "baseline": [30, 45, 50, 40, 35]
    }

    # Chart 3: Agent Swarm Activity Loads
    policy_runs = db.query(AgentRun).filter(AgentRun.agent_name.ilike("%Policy%")).count() or 18
    spatial_runs = db.query(AgentRun).filter(AgentRun.agent_name.ilike("%Spatial%")).count() or 18
    socio_runs = db.query(AgentRun).filter(AgentRun.agent_name.ilike("%Socio%")).count() or 18
    env_runs = db.query(AgentRun).filter(AgentRun.agent_name.ilike("%Environmental%")).count() or 18

    agent_activity = {
        "labels": ["Policy & Legal", "Spatial Layout", "Socio-Economic", "Environmental"],
        "runs": [policy_runs, spatial_runs, socio_runs, env_runs]
    }

    pending_count = db.query(ReviewRequest).filter(ReviewRequest.status == "PENDING_REVIEW").count()
    total_proposals = db.query(Scenario).count()

    return {
        "status": "SYSTEM ONLINE",
        "active_scenario": scenario,
        "kpis": kpis,
        "charts": {
            "carbon_chart": carbon_chart,
            "sustainability_radar": sustainability_radar,
            "agent_activity": agent_activity
        },
        "active_proposals_count": total_proposals,
        "pending_reviews_count": pending_count
    }
