from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field

# --- Base & Project Schemas ---
class ProjectBase(BaseModel):
    name: str = Field(..., example="EcoDistrict Pilot Initiative")
    description: Optional[str] = Field(None, example="Autonomous multi-agent urban zoning and sustainable district design platform prototype.")

class ProjectCreate(ProjectBase):
    pass

class ProjectResponse(ProjectBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# --- Scenario Schemas ---
class ScenarioBase(BaseModel):
    scenario_name: str = Field(..., example="Green Valley District")
    population: int = Field(..., gt=0, example=50000)
    district_area: float = Field(..., gt=0, example=12.0)  # km²
    housing_target: float = Field(..., ge=0, le=100, example=30.0)  # %
    green_space_target: float = Field(..., ge=0, le=100, example=35.0)  # %
    carbon_target: float = Field(..., ge=0, le=100, example=25.0)  # %
    transit_target: float = Field(..., ge=0, le=100, example=80.0)  # %
    building_height: int = Field(..., gt=0, example=12)  # floors
    zoning_type: str = Field(..., example="Mixed Use")

class ScenarioCreate(ScenarioBase):
    project_id: Optional[int] = 1

class ScenarioUpdate(BaseModel):
    scenario_name: Optional[str] = None
    population: Optional[int] = None
    district_area: Optional[float] = None
    housing_target: Optional[float] = None
    green_space_target: Optional[float] = None
    carbon_target: Optional[float] = None
    transit_target: Optional[float] = None
    building_height: Optional[int] = None
    zoning_type: Optional[str] = None

class ScenarioResponse(ScenarioBase):
    id: int
    project_id: int
    status: str
    compliance_score: float
    carbon_reduction: float
    affordability_score: float
    transit_score: float
    green_space_score: float
    created_at: datetime

    class Config:
        from_attributes = True


# --- Zoning Rule Schemas ---
class ZoningRuleBase(BaseModel):
    rule_name: str
    category: str
    requirement: str
    threshold: float
    severity: str = "HIGH"

class ZoningRuleCreate(ZoningRuleBase):
    pass

class ZoningRuleResponse(ZoningRuleBase):
    id: int

    class Config:
        from_attributes = True


# --- Agent Run Schemas ---
class AgentRunResponse(BaseModel):
    id: int
    scenario_id: int
    agent_name: str
    status: str
    result: Optional[str] = None
    started_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# --- Compliance Schemas ---
class ComplianceResultResponse(BaseModel):
    id: int
    scenario_id: int
    rule_id: int
    rule_name: Optional[str] = None
    category: Optional[str] = None
    requirement: Optional[str] = None
    threshold: Optional[float] = None
    current_value: float
    status: str
    message: Optional[str] = None

    class Config:
        from_attributes = True

class ComplianceOverviewResponse(BaseModel):
    scenario_id: int
    scenario_name: str
    overall_score: float
    status: str
    categories: dict
    results: List[ComplianceResultResponse]


# --- Environmental Schemas ---
class EnvironmentalResultResponse(BaseModel):
    id: int
    scenario_id: int
    baseline_carbon: float
    proposed_carbon: float
    carbon_reduction: float
    green_space: float
    heat_risk: str
    renewable_energy_potential: float

    class Config:
        from_attributes = True


# --- Socio-Economic Schemas ---
class SocioeconomicResultResponse(BaseModel):
    id: int
    scenario_id: int
    affordability: float
    transit_access: float
    business_impact: float
    job_creation_index: float
    population_density: float

    class Config:
        from_attributes = True


# --- Review Request Schemas ---
class ReviewActionRequest(BaseModel):
    reviewer_comment: Optional[str] = None

class ReviewRequestResponse(BaseModel):
    id: int
    scenario_id: int
    scenario_name: Optional[str] = None
    population: Optional[int] = None
    density: Optional[float] = None
    green_space: Optional[float] = None
    compliance_score: Optional[float] = None
    carbon_reduction: Optional[float] = None
    risk_level: str
    status: str
    reviewer_comment: Optional[str] = None
    created_at: datetime
    reviewed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# --- System Log Schemas ---
class SystemLogResponse(BaseModel):
    id: int
    scenario_id: Optional[int] = None
    agent_name: str
    action: str
    result: Optional[str] = None
    status: str
    timestamp: datetime

    class Config:
        from_attributes = True


# --- Agent Status Overview Schema ---
class AgentStatusMetric(BaseModel):
    agent_name: str
    role: str
    status: str  # IDLE, RUNNING, COMPLETED, WARNING
    activity_count: int
    last_action: Optional[str] = None
    metrics: dict

class AgentOverviewResponse(BaseModel):
    agents: List[AgentStatusMetric]
    pipeline_state: str
    total_runs: int


# --- Dashboard Aggregated Schema ---
class DashboardKPIs(BaseModel):
    carbon_reduction: float
    legal_compliance: float
    affordable_housing: float
    green_space: float
    transit_accessibility: float

class DashboardChartData(BaseModel):
    carbon_chart: dict
    sustainability_radar: dict
    agent_activity: dict

class DashboardResponse(BaseModel):
    status: str = "SYSTEM ONLINE"
    active_scenario: Optional[ScenarioResponse] = None
    kpis: DashboardKPIs
    charts: DashboardChartData
    active_proposals_count: int
    pending_reviews_count: int
