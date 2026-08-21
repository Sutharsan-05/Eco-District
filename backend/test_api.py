import requests
import json
import time

BASE_URL = "http://127.0.0.1:8000/api"

def run_tests():
    print("==================================================================")
    print(" EcoDistrict Automated API Test Suite (SDG 11 & SDG 13)")
    print("==================================================================")

    # 1. Health Check
    print("\n[1/10] Testing /api/health ...")
    res = requests.get(f"{BASE_URL}/health")
    assert res.status_code == 200, f"Health check failed: {res.text}"
    print("[OK] Health Check Passed:", res.json()["status"])

    # 2. Dashboard
    print("\n[2/10] Testing /api/dashboard ...")
    res = requests.get(f"{BASE_URL}/dashboard")
    assert res.status_code == 200, f"Dashboard failed: {res.text}"
    data = res.json()
    print("[OK] Dashboard Loaded. Active Scenario:", data["active_scenario"]["scenario_name"] if data["active_scenario"] else "None")
    print("  KPIs:", data["kpis"])

    # 3. List Scenarios
    print("\n[3/10] Testing /api/scenarios ...")
    res = requests.get(f"{BASE_URL}/scenarios")
    assert res.status_code == 200
    scenarios = res.json()
    print(f"[OK] Found {len(scenarios)} scenarios.")

    # 4. Create New Scenario
    print("\n[4/10] Testing POST /api/scenarios (Creating 'Metro Transit Hub')...")
    payload = {
        "scenario_name": "Metro Transit Hub Test",
        "population": 85000,
        "district_area": 10.0,
        "housing_target": 35.0,
        "green_space_target": 28.0,
        "carbon_target": 30.0,
        "transit_target": 92.0,
        "building_height": 18,
        "zoning_type": "Sustainable Mixed District"
    }
    res = requests.post(f"{BASE_URL}/scenarios", json=payload)
    assert res.status_code == 201, f"Scenario creation failed: {res.text}"
    new_scenario = res.json()
    scenario_id = new_scenario["id"]
    print(f"[OK] Created Scenario ID #{scenario_id}: {new_scenario['scenario_name']}")

    # 5. Execute Multi-Agent Swarm Synthesis
    print(f"\n[5/10] Testing POST /api/scenarios/{scenario_id}/generate (Multi-Agent Swarm)...")
    res = requests.post(f"{BASE_URL}/scenarios/{scenario_id}/generate")
    assert res.status_code == 200, f"Swarm generation failed: {res.text}"
    gen_result = res.json()["data"]
    print(f"[OK] Agent Swarm Finished. Status: {gen_result['status']}")
    print(f"  Compliance Score: {gen_result['compliance_score']}%")
    print(f"  Carbon Reduction: {gen_result['carbon_reduction']}%")
    print(f"  Affordability: {gen_result['affordability_score']}%")
    print(f"  Transit Access: {gen_result['transit_score']}%")

    # 6. Check Agent Overview
    print("\n[6/10] Testing /api/agents ...")
    res = requests.get(f"{BASE_URL}/agents")
    assert res.status_code == 200
    agents_data = res.json()
    print(f"[OK] Total Swarm Runs: {agents_data['total_runs']}, Active Agents: {len(agents_data['agents'])}")

    # 7. Check Compliance Results
    print(f"\n[7/10] Testing /api/compliance/{scenario_id} ...")
    res = requests.get(f"{BASE_URL}/compliance/{scenario_id}")
    assert res.status_code == 200
    comp = res.json()
    print(f"[OK] Compliance Rules Audited: {len(comp['results'])}, Categories: {comp['categories']}")

    # 8. Check Sustainability & Socio-Economic
    print(f"\n[8/10] Testing Sustainability & Socio-Economic for #{scenario_id} ...")
    res_env = requests.get(f"{BASE_URL}/sustainability/{scenario_id}")
    res_soc = requests.get(f"{BASE_URL}/socio-economic/{scenario_id}")
    assert res_env.status_code == 200
    assert res_soc.status_code == 200
    print(f"[OK] Environmental: Net Carbon Abatement = {res_env.json()['carbon_reduction']}%, Heat Risk = {res_env.json()['heat_risk']}")
    print(f"[OK] Socio-Economic: Affordability = {res_soc.json()['affordability']}%, Business Impact = +{res_soc.json()['business_impact']}%")

    # 9. Human Review Authorization (Approve)
    print(f"\n[9/10] Testing POST /api/reviews/{scenario_id}/approve (HITL Planner Review)...")
    res = requests.post(f"{BASE_URL}/reviews/{scenario_id}/approve", json={"reviewer_comment": "Approved by Senior Urban Planner with density variance buffer."})
    assert res.status_code == 200
    print("[OK] Human Review Approved. New Status:", res.json()["status"])

    # 10. System Logs
    print("\n[10/10] Testing /api/logs ...")
    res = requests.get(f"{BASE_URL}/logs")
    assert res.status_code == 200
    logs = res.json()
    print(f"[OK] System Audit Trail contains {len(logs)} immutable log records.")
    print("  Latest Log:", logs[0]["timestamp"], "|", logs[0]["agent_name"], "|", logs[0]["action"])

    print("\n==================================================================")
    print(" ALL 10 TEST PHASES PASSED WITH ZERO ERRORS!")
    print("==================================================================")

if __name__ == "__main__":
    run_tests()
