import logging
import datetime
from sqlalchemy.orm import Session
from backend.database import engine, SessionLocal, Base
from backend.models import (
    Project, Scenario, ZoningRule, AgentRun,
    ComplianceResult, EnvironmentalResult, SocioeconomicResult,
    ReviewRequest, SystemLog
)

logger = logging.getLogger("ecodistrict.seed")
logging.basicConfig(level=logging.INFO)

def seed_database(db: Session = None):
    close_at_end = False
    if db is None:
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()
        close_at_end = True

    try:
        # Check if already seeded
        if db.query(Project).count() > 0:
            logger.info("Database already contains data. Skipping re-seed.")
            return

        logger.info("Seeding EcoDistrict database with demo project, zoning rules, and initial scenario...")

        # 1. Create Default Project
        project = Project(
            name="EcoDistrict Pilot Initiative",
            description="Autonomous multi-agent urban zoning and sustainable district design platform prototype for SDG 11 (Sustainable Cities) & SDG 13 (Climate Action)."
        )
        db.add(project)
        db.commit()
        db.refresh(project)

        # 2. Create Statutory Zoning Rules
        rules_data = [
            ZoningRule(
                rule_name="Maximum Building Height",
                category="Building Height",
                requirement="Building height must not exceed municipal envelope limit (floors)",
                threshold=15.0,
                severity="HIGH"
            ),
            ZoningRule(
                rule_name="Minimum Green Space Ratio",
                category="Green Space",
                requirement="Minimum allocated public green canopy and park percentage (%)",
                threshold=30.0,
                severity="HIGH"
            ),
            ZoningRule(
                rule_name="Affordable Housing Quota",
                category="Affordable Housing",
                requirement="Minimum percentage of residential units reserved for inclusionary housing (%)",
                threshold=25.0,
                severity="HIGH"
            ),
            ZoningRule(
                rule_name="Maximum Residential Density",
                category="Residential Density",
                requirement="Maximum population density per square kilometer (people/km²)",
                threshold=6000.0,
                severity="MEDIUM"
            ),
            ZoningRule(
                rule_name="Transit Accessibility Radius",
                category="Transit Access",
                requirement="Target population within 500m of high-frequency public transit (%)",
                threshold=75.0,
                severity="HIGH"
            ),
            ZoningRule(
                rule_name="Zoning Compatibility Factor",
                category="Zoning Compatibility",
                requirement="Allowable mixed-use and multi-modal integration index (%)",
                threshold=70.0,
                severity="MEDIUM"
            ),
        ]
        db.add_all(rules_data)
        db.commit()

        # 3. Create Demo Scenario 1: Green Valley District
        scenario1 = Scenario(
            project_id=project.id,
            scenario_name="Green Valley District",
            population=50000,
            district_area=12.0,
            housing_target=30.0,
            green_space_target=35.0,
            carbon_target=25.0,
            transit_target=80.0,
            building_height=12,
            zoning_type="Mixed Use",
            status="PENDING_REVIEW",
            compliance_score=94.0,
            carbon_reduction=24.8,
            affordability_score=31.0,
            transit_score=82.0,
            green_space_score=38.0
        )
        db.add(scenario1)
        db.commit()
        db.refresh(scenario1)

        # 4. Compliance Results for Scenario 1
        comp_results = [
            ComplianceResult(scenario_id=scenario1.id, rule_id=1, current_value=12.0, status="PASS", message="Building height of 12 floors is well within the 15-floor envelope ceiling."),
            ComplianceResult(scenario_id=scenario1.id, rule_id=2, current_value=38.0, status="PASS", message="Green space allocation of 38.0% exceeds the 30% statutory minimum."),
            ComplianceResult(scenario_id=scenario1.id, rule_id=3, current_value=31.0, status="PASS", message="Affordable housing quota of 31.0% satisfies the 25% inclusionary mandate."),
            ComplianceResult(scenario_id=scenario1.id, rule_id=4, current_value=4166.67, status="PASS", message="Population density is 4,166 people/km², compliant with the 6,000 max ceiling."),
            ComplianceResult(scenario_id=scenario1.id, rule_id=5, current_value=82.0, status="PASS", message="Transit connectivity score of 82.0% surpasses the 75% target threshold."),
            ComplianceResult(scenario_id=scenario1.id, rule_id=6, current_value=85.0, status="PASS", message="Mixed-use zoning compatibility is 85.0%, meeting urban diversification criteria.")
        ]
        db.add_all(comp_results)

        # 5. Environmental Results for Scenario 1
        env_result = EnvironmentalResult(
            scenario_id=scenario1.id,
            baseline_carbon=12500.0,
            proposed_carbon=9400.0,
            carbon_reduction=24.8,
            green_space=38.0,
            heat_risk="Low",
            renewable_energy_potential=72.0
        )
        db.add(env_result)

        # 6. Socioeconomic Results for Scenario 1
        socio_result = SocioeconomicResult(
            scenario_id=scenario1.id,
            affordability=31.0,
            transit_access=82.0,
            business_impact=14.0,
            job_creation_index=88.5,
            population_density=4166.67
        )
        db.add(socio_result)

        # 7. Agent Runs for Scenario 1
        now = datetime.datetime.utcnow()
        agent_runs = [
            AgentRun(scenario_id=scenario1.id, agent_name="Policy & Legal Agent", status="COMPLETED", result="Evaluated 6 municipal bylaws. Found 0 violations, 0 warnings. Compliance score: 94.0%.", started_at=now, completed_at=now),
            AgentRun(scenario_id=scenario1.id, agent_name="Spatial Layout Agent", status="COMPLETED", result="Allocated 38% green space, 35% residential, 15% commercial, 7% transit, 5% civic.", started_at=now, completed_at=now),
            AgentRun(scenario_id=scenario1.id, agent_name="Socio-Economic Agent", status="COMPLETED", result="Affordability index 31%, transit accessibility 82%, projected local business boost +14%.", started_at=now, completed_at=now),
            AgentRun(scenario_id=scenario1.id, agent_name="Environmental Impact Agent", status="COMPLETED", result="District carbon reduced by 24.8% (12,500 -> 9,400 tCO2/yr). Micro-climate heat risk rated Low.", started_at=now, completed_at=now)
        ]
        db.add_all(agent_runs)

        # 8. Review Request for Scenario 1
        review = ReviewRequest(
            scenario_id=scenario1.id,
            status="PENDING_REVIEW",
            reviewer_comment="Proposal ready for municipal planning board sign-off on mixed-use density transition and transit corridor allocation.",
            risk_level="LOW",
            created_at=now
        )
        db.add(review)

        # 9. System Logs for Scenario 1
        logs = [
            SystemLog(scenario_id=scenario1.id, agent_name="System Orchestrator", action="Ingested spatial & demographic parameters for Green Valley District", result="Initialized scenario context with 50,000 residents across 12 km²", status="INFO", timestamp=now - datetime.timedelta(minutes=5)),
            SystemLog(scenario_id=scenario1.id, agent_name="Policy & Legal Agent", action="Parsed municipal building codes & zoning constraints", result="Verified height limit <= 15 floors and inclusionary zoning quota", status="COMPLETED", timestamp=now - datetime.timedelta(minutes=4)),
            SystemLog(scenario_id=scenario1.id, agent_name="Spatial Layout Agent", action="Synthesized 2D parcel allocation & green corridor geometry", result="Constructed multi-modal grid with 38% protected green canopy", status="COMPLETED", timestamp=now - datetime.timedelta(minutes=3)),
            SystemLog(scenario_id=scenario1.id, agent_name="Socio-Economic Agent", action="Computed housing affordability and transit reach matrix", result="Simulated 15-minute city radius and local commerce stimulation (+14%)", status="COMPLETED", timestamp=now - datetime.timedelta(minutes=2)),
            SystemLog(scenario_id=scenario1.id, agent_name="Environmental Impact Agent", action="Calculated carbon abatement curve and urban heat index", result="Achieved 24.8% net carbon reduction; heat risk indexed as Low", status="COMPLETED", timestamp=now - datetime.timedelta(minutes=1)),
            SystemLog(scenario_id=scenario1.id, agent_name="Human Review Gate", action="Dispatched scenario to Human Review Center", result="Scenario routed to municipal planning board for final authorization", status="COMPLETED", timestamp=now)
        ]
        db.add_all(logs)

        # Commit everything
        db.commit()
        logger.info("Successfully seeded EcoDistrict database!")

    except Exception as e:
        db.rollback()
        logger.error(f"Error seeding database: {e}")
        raise e
    finally:
        if close_at_end:
            db.close()

if __name__ == "__main__":
    seed_database()
