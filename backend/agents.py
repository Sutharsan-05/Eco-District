import datetime
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from backend.models import (
    Scenario, ZoningRule, AgentRun, ComplianceResult,
    EnvironmentalResult, SocioeconomicResult, ReviewRequest, SystemLog
)

# ==============================================================================
# 1. Policy & Legal Agent
# ==============================================================================
def run_policy_agent(scenario: Scenario, rules: List[ZoningRule]) -> Dict[str, Any]:
    """
    Policy & Legal Agent parses municipal building codes, checks statutory rules,
    and identifies possible zoning violations or warnings.
    """
    results = []
    violations = 0
    warnings = 0
    passed = 0
    density = scenario.population / scenario.district_area if scenario.district_area > 0 else 0

    for rule in rules:
        status = "PASS"
        current_val = 0.0
        msg = ""

        if "height" in rule.rule_name.lower() or rule.category == "Building Height":
            current_val = float(scenario.building_height)
            if current_val > rule.threshold:
                status = "FAIL"
                violations += 1
                msg = f"Proposed height of {int(current_val)} floors exceeds maximum zoning limit of {int(rule.threshold)} floors."
            elif current_val > (rule.threshold * 0.85):
                status = "WARNING"
                warnings += 1
                msg = f"Building height of {int(current_val)} floors approaches upper zoning envelope limit ({int(rule.threshold)} floors)."
            else:
                passed += 1
                msg = f"Building height of {int(current_val)} floors is safely compliant with the {int(rule.threshold)}-floor limit."

        elif "green space" in rule.rule_name.lower() or rule.category == "Green Space":
            current_val = float(scenario.green_space_target)
            if current_val < (rule.threshold * 0.8):
                status = "FAIL"
                violations += 1
                msg = f"Green space allocation of {current_val:.1f}% fails minimum statutory requirement of {rule.threshold:.1f}%."
            elif current_val < rule.threshold:
                status = "WARNING"
                warnings += 1
                msg = f"Green space allocation of {current_val:.1f}% is slightly below the recommended target ({rule.threshold:.1f}%)."
            else:
                passed += 1
                msg = f"Green space target of {current_val:.1f}% satisfies the statutory minimum ({rule.threshold:.1f}%)."

        elif "affordable" in rule.rule_name.lower() or rule.category == "Affordable Housing":
            current_val = float(scenario.housing_target)
            if current_val < (rule.threshold * 0.7):
                status = "FAIL"
                violations += 1
                msg = f"Affordable housing target of {current_val:.1f}% violates municipal inclusionary threshold ({rule.threshold:.1f}%)."
            elif current_val < rule.threshold:
                status = "WARNING"
                warnings += 1
                msg = f"Affordable housing target of {current_val:.1f}% falls slightly below guideline ({rule.threshold:.1f}%)."
            else:
                passed += 1
                msg = f"Affordable housing target of {current_val:.1f}% meets municipal inclusionary requirements ({rule.threshold:.1f}%)."

        elif "density" in rule.rule_name.lower() or rule.category == "Residential Density":
            current_val = float(density)
            if current_val > rule.threshold:
                status = "FAIL"
                violations += 1
                msg = f"Calculated density of {current_val:.1f} people/km² exceeds maximum urban density cap ({rule.threshold:.1f})."
            elif current_val > (rule.threshold * 0.85):
                status = "WARNING"
                warnings += 1
                msg = f"Calculated density of {current_val:.1f} people/km² is near maximum permissible threshold."
            else:
                passed += 1
                msg = f"Population density of {current_val:.1f} people/km² is well within municipal capacity."

        elif "transit" in rule.rule_name.lower() or rule.category == "Transit Access":
            current_val = float(scenario.transit_target)
            if current_val < (rule.threshold * 0.7):
                status = "FAIL"
                violations += 1
                msg = f"Transit connectivity target of {current_val:.1f}% fails public transit mandate ({rule.threshold:.1f}%)."
            elif current_val < rule.threshold:
                status = "WARNING"
                warnings += 1
                msg = f"Transit connectivity target of {current_val:.1f}% needs improvement to reach statutory threshold ({rule.threshold:.1f}%)."
            else:
                passed += 1
                msg = f"Transit accessibility index of {current_val:.1f}% meets urban transit accessibility criteria."

        else:
            # Default compatibility
            current_val = 85.0
            if "mixed" in scenario.zoning_type.lower() or "sustainable" in scenario.zoning_type.lower():
                status = "PASS"
                passed += 1
                msg = f"Zoning classification '{scenario.zoning_type}' is highly compatible with sustainable district guidelines."
            else:
                status = "WARNING"
                warnings += 1
                current_val = 68.0
                msg = f"Single-purpose zoning '{scenario.zoning_type}' requires additional mixed-use integration review."

        results.append({
            "rule_id": rule.id,
            "rule_name": rule.rule_name,
            "category": rule.category,
            "requirement": rule.requirement,
            "threshold": rule.threshold,
            "current_value": round(current_val, 2),
            "status": status,
            "message": msg
        })

    total_rules = max(1, len(rules))
    # Compliance calculation: PASS=100%, WARNING=60%, FAIL=0%
    score = (passed * 100.0 + warnings * 60.0 + violations * 0.0) / total_rules
    compliance_score = round(min(100.0, max(0.0, score)), 1)

    agent_status = "COMPLETED"
    if violations > 0:
        agent_status = "WARNING" if violations == 1 else "FAILED"
    elif warnings > 0:
        agent_status = "COMPLETED"

    summary_result = f"Evaluated {total_rules} municipal bylaws. Found {violations} violations, {warnings} warnings. Overall compliance score: {compliance_score}%."

    return {
        "agent_name": "Policy & Legal Agent",
        "status": agent_status,
        "compliance_score": compliance_score,
        "rules_checked": total_rules,
        "violations": violations,
        "warnings": warnings,
        "results": results,
        "summary": summary_result
    }


# ==============================================================================
# 2. Spatial Layout Agent
# ==============================================================================
def run_spatial_agent(scenario: Scenario) -> Dict[str, Any]:
    """
    Spatial Layout Agent generates neighborhood density concepts,
    green-space allocations, and spatial planning parcel distributions.
    """
    is_sustainable = "sustainable" in scenario.zoning_type.lower() or "mixed" in scenario.zoning_type.lower()
    
    # 1. Green Space Allocation
    green_alloc = round(min(50.0, max(15.0, scenario.green_space_target + (3.0 if is_sustainable else 0.0))), 1)
    
    # 2. Residential Allocation
    res_alloc = round(max(20.0, 48.0 - (green_alloc * 0.3) + (scenario.housing_target * 0.15)), 1)
    
    # 3. Transit & Mobility Corridor
    transit_alloc = round(min(12.0, max(6.0, scenario.transit_target * 0.1)), 1)
    
    # 4. Civic & Public Infrastructure
    civic_alloc = 6.0
    
    # 5. Commercial & Mixed Business
    comm_alloc = round(max(10.0, 100.0 - (green_alloc + res_alloc + transit_alloc + civic_alloc)), 1)
    
    # Recalculate to ensure exactly 100.0%
    remainder = round(100.0 - (green_alloc + res_alloc + comm_alloc + transit_alloc + civic_alloc), 1)
    comm_alloc = round(comm_alloc + remainder, 1)

    density_score = round(min(100.0, max(30.0, 100.0 - abs((scenario.population / scenario.district_area) - 4000.0) / 40.0)), 1)

    summary = (
        f"Spatial grid generated: {green_alloc}% Green Canopy, {res_alloc}% Residential, "
        f"{comm_alloc}% Commercial/Mixed, {transit_alloc}% Mobility, {civic_alloc}% Civic. Density score: {density_score}/100."
    )

    return {
        "agent_name": "Spatial Layout Agent",
        "status": "COMPLETED",
        "density_score": density_score,
        "green_space_allocated": green_alloc,
        "land_allocation": {
            "green_space": green_alloc,
            "residential": res_alloc,
            "commercial": comm_alloc,
            "transit": transit_alloc,
            "civic": civic_alloc
        },
        "summary": summary
    }


# ==============================================================================
# 3. Socio-Economic Agent
# ==============================================================================
def run_socioeconomic_agent(scenario: Scenario) -> Dict[str, Any]:
    """
    Socio-Economic Agent evaluates housing affordability, transit access,
    local business impact, and employment accessibility.
    """
    density = round(scenario.population / scenario.district_area, 2) if scenario.district_area > 0 else 4000.0
    
    # Affordability score
    affordability = round(min(100.0, max(10.0, scenario.housing_target * 1.05 + 1.5)), 1)
    
    # Transit accessibility score
    transit_access = round(min(100.0, max(15.0, scenario.transit_target * 1.025)), 1)
    
    # Local business impact percentage
    mixed_boost = 14.0 if "mixed" in scenario.zoning_type.lower() else (18.0 if "sustainable" in scenario.zoning_type.lower() else 8.0)
    business_impact = round(mixed_boost + (scenario.population / 25000.0) * 1.5 - (scenario.building_height * 0.15), 1)
    
    # Job creation index
    job_creation = round(min(98.0, 75.0 + (business_impact * 0.8) + (scenario.district_area * 0.5)), 1)

    summary = (
        f"Housing affordability index {affordability}%, transit accessibility {transit_access}%, "
        f"local business impact projection +{business_impact}%, job creation index {job_creation}."
    )

    return {
        "agent_name": "Socio-Economic Agent",
        "status": "COMPLETED",
        "affordability": affordability,
        "transit_access": transit_access,
        "business_impact": business_impact,
        "job_creation_index": job_creation,
        "population_density": density,
        "summary": summary
    }


# ==============================================================================
# 4. Environmental Impact Agent
# ==============================================================================
def run_environmental_agent(scenario: Scenario, spatial_green: float) -> Dict[str, Any]:
    """
    Environmental Impact Agent calculates district carbon footprint,
    carbon reduction percentage, urban heat island risk, and renewable potential.
    """
    # Baseline carbon calculation: 0.25 tCO2 per capita per year
    baseline_carbon = round(scenario.population * 0.25, 2)
    
    # Calculate carbon reduction factor based on targets
    mitigation_factor = (
        (scenario.carbon_target * 0.45) +
        (spatial_green * 0.30) +
        (scenario.transit_target * 0.25)
    ) / 100.0
    
    mitigation_factor = min(0.55, max(0.12, mitigation_factor))
    carbon_reduction = round(mitigation_factor * 100.0, 1)
    proposed_carbon = round(baseline_carbon * (1.0 - (carbon_reduction / 100.0)), 2)

    # Urban heat island risk
    if spatial_green >= 35.0:
        heat_risk = "Low"
    elif spatial_green >= 22.0:
        heat_risk = "Moderate"
    else:
        heat_risk = "High"

    # Renewable energy potential
    renewable_potential = round(min(95.0, max(45.0, 52.0 + (scenario.district_area * 1.4) + (scenario.carbon_target * 0.25))), 1)

    summary = (
        f"District carbon reduced by {carbon_reduction}% ({baseline_carbon:,.0f} -> {proposed_carbon:,.0f} tCO2/yr). "
        f"Heat risk indexed as {heat_risk}. Renewable energy potential {renewable_potential}%."
    )

    return {
        "agent_name": "Environmental Impact Agent",
        "status": "COMPLETED",
        "baseline_carbon": baseline_carbon,
        "proposed_carbon": proposed_carbon,
        "carbon_reduction": carbon_reduction,
        "green_space": spatial_green,
        "heat_risk": heat_risk,
        "renewable_energy_potential": renewable_potential,
        "summary": summary
    }


# ==============================================================================
# Multi-Agent Execution Orchestrator
# ==============================================================================
def execute_agent_swarm(db: Session, scenario_id: int) -> Dict[str, Any]:
    """
    Executes the 4 specialist agents in deterministic pipeline order:
    Policy -> Spatial -> Socio-Economic -> Environmental -> Human Review Gate.
    Persists all agent runs, compliance results, environmental metrics,
    socio-economic evaluations, logs, and review state in the database.
    """
    scenario = db.query(Scenario).filter(Scenario.id == scenario_id).first()
    if not scenario:
        raise ValueError(f"Scenario with ID {scenario_id} not found.")

    rules = db.query(ZoningRule).all()
    scenario.status = "RUNNING"
    db.commit()

    start_time = datetime.datetime.utcnow()

    # Log generation start
    db.add(SystemLog(
        scenario_id=scenario.id,
        agent_name="System Orchestrator",
        action="Initiated autonomous multi-agent urban planning synthesis",
        result=f"Processing scenario '{scenario.scenario_name}' with {scenario.population:,} target population.",
        status="INFO",
        timestamp=start_time
    ))
    db.commit()

    # 1. Execute Policy & Legal Agent
    policy_res = run_policy_agent(scenario, rules)
    agent_run_1 = AgentRun(
        scenario_id=scenario.id,
        agent_name=policy_res["agent_name"],
        status=policy_res["status"],
        result=policy_res["summary"],
        started_at=start_time,
        completed_at=datetime.datetime.utcnow()
    )
    db.add(agent_run_1)

    # Clear prior compliance results for this scenario
    db.query(ComplianceResult).filter(ComplianceResult.scenario_id == scenario.id).delete()
    for item in policy_res["results"]:
        db.add(ComplianceResult(
            scenario_id=scenario.id,
            rule_id=item["rule_id"],
            current_value=item["current_value"],
            status=item["status"],
            message=item["message"]
        ))

    db.add(SystemLog(
        scenario_id=scenario.id,
        agent_name="Policy & Legal Agent",
        action="Verified statutory zoning rules & municipal bylaws",
        result=f"Score: {policy_res['compliance_score']}%. {policy_res['violations']} violations, {policy_res['warnings']} warnings.",
        status=policy_res["status"],
        timestamp=datetime.datetime.utcnow()
    ))
    db.commit()

    # 2. Execute Spatial Layout Agent
    spatial_res = run_spatial_agent(scenario)
    agent_run_2 = AgentRun(
        scenario_id=scenario.id,
        agent_name=spatial_res["agent_name"],
        status=spatial_res["status"],
        result=spatial_res["summary"],
        started_at=datetime.datetime.utcnow(),
        completed_at=datetime.datetime.utcnow()
    )
    db.add(agent_run_2)
    db.add(SystemLog(
        scenario_id=scenario.id,
        agent_name="Spatial Layout Agent",
        action="Synthesized spatial parcel allocation & density grid",
        result=f"Allocated {spatial_res['green_space_allocated']}% green space, density score {spatial_res['density_score']}/100.",
        status="COMPLETED",
        timestamp=datetime.datetime.utcnow()
    ))
    db.commit()

    # 3. Execute Socio-Economic Agent
    socio_res = run_socioeconomic_agent(scenario)
    agent_run_3 = AgentRun(
        scenario_id=scenario.id,
        agent_name=socio_res["agent_name"],
        status=socio_res["status"],
        result=socio_res["summary"],
        started_at=datetime.datetime.utcnow(),
        completed_at=datetime.datetime.utcnow()
    )
    db.add(agent_run_3)

    # Upsert socioeconomic results
    db.query(SocioeconomicResult).filter(SocioeconomicResult.scenario_id == scenario.id).delete()
    db.add(SocioeconomicResult(
        scenario_id=scenario.id,
        affordability=socio_res["affordability"],
        transit_access=socio_res["transit_access"],
        business_impact=socio_res["business_impact"],
        job_creation_index=socio_res["job_creation_index"],
        population_density=socio_res["population_density"]
    ))

    db.add(SystemLog(
        scenario_id=scenario.id,
        agent_name="Socio-Economic Agent",
        action="Evaluated housing equity, transit reach & commercial vibrancy",
        result=f"Affordability {socio_res['affordability']}%, transit access {socio_res['transit_access']}%, business boost +{socio_res['business_impact']}%.",
        status="COMPLETED",
        timestamp=datetime.datetime.utcnow()
    ))
    db.commit()

    # 4. Execute Environmental Impact Agent
    env_res = run_environmental_agent(scenario, spatial_res["green_space_allocated"])
    agent_run_4 = AgentRun(
        scenario_id=scenario.id,
        agent_name=env_res["agent_name"],
        status=env_res["status"],
        result=env_res["summary"],
        started_at=datetime.datetime.utcnow(),
        completed_at=datetime.datetime.utcnow()
    )
    db.add(agent_run_4)

    # Upsert environmental results
    db.query(EnvironmentalResult).filter(EnvironmentalResult.scenario_id == scenario.id).delete()
    db.add(EnvironmentalResult(
        scenario_id=scenario.id,
        baseline_carbon=env_res["baseline_carbon"],
        proposed_carbon=env_res["proposed_carbon"],
        carbon_reduction=env_res["carbon_reduction"],
        green_space=env_res["green_space"],
        heat_risk=env_res["heat_risk"],
        renewable_energy_potential=env_res["renewable_energy_potential"]
    ))

    db.add(SystemLog(
        scenario_id=scenario.id,
        agent_name="Environmental Impact Agent",
        action="Computed carbon abatement trajectory & micro-climate heat index",
        result=f"Net carbon reduction {env_res['carbon_reduction']}%. Heat risk: {env_res['heat_risk']}.",
        status="COMPLETED",
        timestamp=datetime.datetime.utcnow()
    ))
    db.commit()

    # 5. Human Review Gate (HITL) Rule Evaluation
    density = scenario.population / scenario.district_area if scenario.district_area > 0 else 0
    requires_review = (
        policy_res["compliance_score"] < 90.0 or
        density > 5500.0 or
        policy_res["violations"] > 0 or
        scenario.building_height > 15
    )

    if requires_review:
        final_status = "PENDING_REVIEW"
        risk_level = "HIGH" if (policy_res["violations"] > 0 or policy_res["compliance_score"] < 75.0) else "MODERATE"
        comment = (
            f"Automated Human Review flagged: Compliance score {policy_res['compliance_score']}% "
            f"with {policy_res['violations']} violations and density of {density:.0f} ppl/km²."
        )
    else:
        final_status = "AUTO_VALIDATED"
        risk_level = "LOW"
        comment = "Autonomous swarm verification passed all statutory thresholds and sustainability benchmarks."

    # Update scenario metrics
    scenario.status = final_status
    scenario.compliance_score = policy_res["compliance_score"]
    scenario.carbon_reduction = env_res["carbon_reduction"]
    scenario.affordability_score = socio_res["affordability"]
    scenario.transit_score = socio_res["transit_access"]
    scenario.green_space_score = spatial_res["green_space_allocated"]

    # Upsert review request
    db.query(ReviewRequest).filter(ReviewRequest.scenario_id == scenario.id).delete()
    db.add(ReviewRequest(
        scenario_id=scenario.id,
        status=final_status,
        reviewer_comment=comment,
        risk_level=risk_level,
        created_at=datetime.datetime.utcnow()
    ))

    db.add(SystemLog(
        scenario_id=scenario.id,
        agent_name="Human Review Gate",
        action=f"Applied automated HITL rule criteria -> Status: {final_status}",
        result=comment,
        status="COMPLETED" if final_status == "AUTO_VALIDATED" else "WARNING",
        timestamp=datetime.datetime.utcnow()
    ))

    db.commit()
    db.refresh(scenario)

    return {
        "scenario_id": scenario.id,
        "scenario_name": scenario.scenario_name,
        "status": final_status,
        "compliance_score": scenario.compliance_score,
        "carbon_reduction": scenario.carbon_reduction,
        "affordability_score": scenario.affordability_score,
        "transit_score": scenario.transit_score,
        "green_space_score": scenario.green_space_score,
        "policy": policy_res,
        "spatial": spatial_res,
        "socioeconomic": socio_res,
        "environmental": env_res,
        "requires_human_review": requires_review
    }
