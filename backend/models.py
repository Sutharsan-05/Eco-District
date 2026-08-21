import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Text, DateTime, ForeignKey
)
from sqlalchemy.orm import relationship
from backend.database import Base

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    scenarios = relationship("Scenario", back_populates="project", cascade="all, delete-orphan")


class Scenario(Base):
    __tablename__ = "scenarios"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    scenario_name = Column(String(255), nullable=False)
    population = Column(Integer, nullable=False)
    district_area = Column(Float, nullable=False)  # km²
    housing_target = Column(Float, nullable=False)  # %
    green_space_target = Column(Float, nullable=False)  # %
    carbon_target = Column(Float, nullable=False)  # %
    transit_target = Column(Float, nullable=False)  # %
    building_height = Column(Integer, nullable=False)  # floors
    zoning_type = Column(String(100), nullable=False)
    
    # Calculated / state metrics
    status = Column(String(50), default="DRAFT")  # DRAFT, RUNNING, COMPLETED, PENDING_REVIEW, APPROVED, REJECTED, REVISION_REQUIRED, AUTO_VALIDATED
    compliance_score = Column(Float, default=0.0)
    carbon_reduction = Column(Float, default=0.0)
    affordability_score = Column(Float, default=0.0)
    transit_score = Column(Float, default=0.0)
    green_space_score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="scenarios")
    agent_runs = relationship("AgentRun", back_populates="scenario", cascade="all, delete-orphan")
    compliance_results = relationship("ComplianceResult", back_populates="scenario", cascade="all, delete-orphan")
    environmental_results = relationship("EnvironmentalResult", back_populates="scenario", cascade="all, delete-orphan", uselist=False)
    socioeconomic_results = relationship("SocioeconomicResult", back_populates="scenario", cascade="all, delete-orphan", uselist=False)
    review_requests = relationship("ReviewRequest", back_populates="scenario", cascade="all, delete-orphan")
    logs = relationship("SystemLog", back_populates="scenario", cascade="all, delete-orphan")


class ZoningRule(Base):
    __tablename__ = "zoning_rules"

    id = Column(Integer, primary_key=True, index=True)
    rule_name = Column(String(255), nullable=False)
    category = Column(String(100), nullable=False)  # Building Height, Green Space, Affordable Housing, Density, Transit, Zoning
    requirement = Column(String(255), nullable=False)
    threshold = Column(Float, nullable=False)
    severity = Column(String(50), default="HIGH")  # HIGH, MEDIUM, LOW

    compliance_results = relationship("ComplianceResult", back_populates="rule", cascade="all, delete-orphan")


class AgentRun(Base):
    __tablename__ = "agent_runs"

    id = Column(Integer, primary_key=True, index=True)
    scenario_id = Column(Integer, ForeignKey("scenarios.id", ondelete="CASCADE"), nullable=False)
    agent_name = Column(String(100), nullable=False)  # Policy & Legal Agent, Spatial Layout Agent, Socio-Economic Agent, Environmental Impact Agent
    status = Column(String(50), nullable=False, default="IDLE")  # IDLE, RUNNING, COMPLETED, WARNING, FAILED
    result = Column(Text, nullable=True)
    started_at = Column(DateTime, default=datetime.datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    scenario = relationship("Scenario", back_populates="agent_runs")


class ComplianceResult(Base):
    __tablename__ = "compliance_results"

    id = Column(Integer, primary_key=True, index=True)
    scenario_id = Column(Integer, ForeignKey("scenarios.id", ondelete="CASCADE"), nullable=False)
    rule_id = Column(Integer, ForeignKey("zoning_rules.id", ondelete="CASCADE"), nullable=False)
    current_value = Column(Float, nullable=False)
    status = Column(String(50), nullable=False)  # PASS, WARNING, FAIL
    message = Column(Text, nullable=True)

    scenario = relationship("Scenario", back_populates="compliance_results")
    rule = relationship("ZoningRule", back_populates="compliance_results")


class EnvironmentalResult(Base):
    __tablename__ = "environmental_results"

    id = Column(Integer, primary_key=True, index=True)
    scenario_id = Column(Integer, ForeignKey("scenarios.id", ondelete="CASCADE"), nullable=False, unique=True)
    baseline_carbon = Column(Float, nullable=False)  # tCO2/year
    proposed_carbon = Column(Float, nullable=False)  # tCO2/year
    carbon_reduction = Column(Float, nullable=False)  # %
    green_space = Column(Float, nullable=False)  # %
    heat_risk = Column(String(50), nullable=False)  # Low, Moderate, High
    renewable_energy_potential = Column(Float, default=72.0)  # %

    scenario = relationship("Scenario", back_populates="environmental_results")


class SocioeconomicResult(Base):
    __tablename__ = "socioeconomic_results"

    id = Column(Integer, primary_key=True, index=True)
    scenario_id = Column(Integer, ForeignKey("scenarios.id", ondelete="CASCADE"), nullable=False, unique=True)
    affordability = Column(Float, nullable=False)  # %
    transit_access = Column(Float, nullable=False)  # %
    business_impact = Column(Float, nullable=False)  # % change
    job_creation_index = Column(Float, default=85.0)
    population_density = Column(Float, default=4000.0)  # people/km²

    scenario = relationship("Scenario", back_populates="socioeconomic_results")


class ReviewRequest(Base):
    __tablename__ = "review_requests"

    id = Column(Integer, primary_key=True, index=True)
    scenario_id = Column(Integer, ForeignKey("scenarios.id", ondelete="CASCADE"), nullable=False)
    status = Column(String(50), default="PENDING_REVIEW")  # PENDING_REVIEW, APPROVED, REJECTED, REVISION_REQUIRED, AUTO_VALIDATED
    reviewer_comment = Column(Text, nullable=True)
    risk_level = Column(String(50), default="MODERATE")  # LOW, MODERATE, HIGH
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    reviewed_at = Column(DateTime, nullable=True)

    scenario = relationship("Scenario", back_populates="review_requests")


class SystemLog(Base):
    __tablename__ = "system_logs"

    id = Column(Integer, primary_key=True, index=True)
    scenario_id = Column(Integer, ForeignKey("scenarios.id", ondelete="SET NULL"), nullable=True)
    agent_name = Column(String(100), nullable=False)
    action = Column(String(255), nullable=False)
    result = Column(Text, nullable=True)
    status = Column(String(50), nullable=False)  # COMPLETED, WARNING, ERROR, INFO
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    scenario = relationship("Scenario", back_populates="logs")
