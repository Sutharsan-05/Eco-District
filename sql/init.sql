-- ==============================================================================
-- EcoDistrict: Autonomous Urban Zoning & Sustainable District Design Swarm
-- PostgreSQL Database Initialization Script (SDG 11 & SDG 13)
-- ==============================================================================

-- Drop tables in reverse order of dependencies if they exist
DROP TABLE IF EXISTS system_logs CASCADE;
DROP TABLE IF EXISTS review_requests CASCADE;
DROP TABLE IF EXISTS socioeconomic_results CASCADE;
DROP TABLE IF EXISTS environmental_results CASCADE;
DROP TABLE IF EXISTS compliance_results CASCADE;
DROP TABLE IF EXISTS agent_runs CASCADE;
DROP TABLE IF EXISTS zoning_rules CASCADE;
DROP TABLE IF EXISTS scenarios CASCADE;
DROP TABLE IF EXISTS projects CASCADE;

-- 1. Projects table
CREATE TABLE projects (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 2. Scenarios table
CREATE TABLE scenarios (
    id SERIAL PRIMARY KEY,
    project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
    scenario_name VARCHAR(255) NOT NULL,
    population INTEGER NOT NULL,
    district_area NUMERIC(10, 2) NOT NULL, -- in km²
    housing_target NUMERIC(5, 2) NOT NULL, -- %
    green_space_target NUMERIC(5, 2) NOT NULL, -- %
    carbon_target NUMERIC(5, 2) NOT NULL, -- %
    transit_target NUMERIC(5, 2) NOT NULL, -- %
    building_height INTEGER NOT NULL, -- floors
    zoning_type VARCHAR(100) NOT NULL,
    status VARCHAR(50) DEFAULT 'DRAFT', -- DRAFT, RUNNING, COMPLETED, PENDING_REVIEW, APPROVED, REJECTED, REVISION_REQUIRED, AUTO_VALIDATED
    compliance_score NUMERIC(5, 2) DEFAULT 0.0,
    carbon_reduction NUMERIC(5, 2) DEFAULT 0.0,
    affordability_score NUMERIC(5, 2) DEFAULT 0.0,
    transit_score NUMERIC(5, 2) DEFAULT 0.0,
    green_space_score NUMERIC(5, 2) DEFAULT 0.0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 3. Zoning Rules table
CREATE TABLE zoning_rules (
    id SERIAL PRIMARY KEY,
    rule_name VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL, -- Building Height, Green Space, Affordable Housing, Density, Transit, Zoning
    requirement VARCHAR(255) NOT NULL,
    threshold NUMERIC(10, 2) NOT NULL,
    severity VARCHAR(50) DEFAULT 'HIGH' -- HIGH, MEDIUM, LOW
);

-- 4. Agent Runs table
CREATE TABLE agent_runs (
    id SERIAL PRIMARY KEY,
    scenario_id INTEGER REFERENCES scenarios(id) ON DELETE CASCADE,
    agent_name VARCHAR(100) NOT NULL, -- Policy & Legal Agent, Spatial Layout Agent, Socio-Economic Agent, Environmental Impact Agent
    status VARCHAR(50) NOT NULL, -- IDLE, RUNNING, COMPLETED, WARNING, FAILED
    result TEXT,
    started_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE
);

-- 5. Compliance Results table
CREATE TABLE compliance_results (
    id SERIAL PRIMARY KEY,
    scenario_id INTEGER REFERENCES scenarios(id) ON DELETE CASCADE,
    rule_id INTEGER REFERENCES zoning_rules(id) ON DELETE CASCADE,
    current_value NUMERIC(10, 2) NOT NULL,
    status VARCHAR(50) NOT NULL, -- PASS, WARNING, FAIL
    message TEXT
);

-- 6. Environmental Results table
CREATE TABLE environmental_results (
    id SERIAL PRIMARY KEY,
    scenario_id INTEGER REFERENCES scenarios(id) ON DELETE CASCADE,
    baseline_carbon NUMERIC(12, 2) NOT NULL, -- tCO2/year
    proposed_carbon NUMERIC(12, 2) NOT NULL, -- tCO2/year
    carbon_reduction NUMERIC(5, 2) NOT NULL, -- %
    green_space NUMERIC(5, 2) NOT NULL, -- %
    heat_risk VARCHAR(50) NOT NULL, -- Low, Moderate, High
    renewable_energy_potential NUMERIC(5, 2) DEFAULT 72.0
);

-- 7. Socioeconomic Results table
CREATE TABLE socioeconomic_results (
    id SERIAL PRIMARY KEY,
    scenario_id INTEGER REFERENCES scenarios(id) ON DELETE CASCADE,
    affordability NUMERIC(5, 2) NOT NULL, -- %
    transit_access NUMERIC(5, 2) NOT NULL, -- %
    business_impact NUMERIC(5, 2) NOT NULL, -- % change (+14.0%)
    job_creation_index NUMERIC(5, 2) DEFAULT 88.5,
    population_density NUMERIC(10, 2) DEFAULT 4166.67 -- people/km²
);

-- 8. Review Requests table (Human-in-the-Loop)
CREATE TABLE review_requests (
    id SERIAL PRIMARY KEY,
    scenario_id INTEGER REFERENCES scenarios(id) ON DELETE CASCADE,
    status VARCHAR(50) DEFAULT 'PENDING_REVIEW', -- PENDING_REVIEW, APPROVED, REJECTED, REVISION_REQUIRED, AUTO_VALIDATED
    reviewer_comment TEXT,
    risk_level VARCHAR(50) DEFAULT 'MODERATE', -- LOW, MODERATE, HIGH
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    reviewed_at TIMESTAMP WITH TIME ZONE
);

-- 9. System Logs table
CREATE TABLE system_logs (
    id SERIAL PRIMARY KEY,
    scenario_id INTEGER REFERENCES scenarios(id) ON DELETE SET NULL,
    agent_name VARCHAR(100) NOT NULL,
    action VARCHAR(255) NOT NULL,
    result TEXT,
    status VARCHAR(50) NOT NULL, -- COMPLETED, WARNING, ERROR, INFO
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ==============================================================================
-- Initial Seed Data
-- ==============================================================================

-- Seed Project
INSERT INTO projects (name, description) 
VALUES ('EcoDistrict Pilot Initiative', 'Autonomous multi-agent urban zoning and sustainable district design platform prototype for SDG 11 & SDG 13.');

-- Seed Zoning Rules
INSERT INTO zoning_rules (rule_name, category, requirement, threshold, severity) VALUES
('Maximum Building Height', 'Building Height', 'Building height must not exceed municipal envelope (floors)', 15.00, 'HIGH'),
('Minimum Green Space Ratio', 'Green Space', 'Minimum allocated public green space percentage', 30.00, 'HIGH'),
('Affordable Housing Quota', 'Affordable Housing', 'Minimum percentage of units reserved for affordable housing', 25.00, 'HIGH'),
('Maximum Residential Density', 'Residential Density', 'Max density per square kilometer (people/km²)', 6000.00, 'MEDIUM'),
('Transit Accessibility Radius', 'Transit Access', 'Minimum transit connectivity coverage target percentage', 75.00, 'HIGH'),
('Zoning Compatibility Factor', 'Zoning Compatibility', 'Allowable mixed-use integration threshold percentage', 70.00, 'MEDIUM');

-- Seed Demo Scenario (Green Valley District)
INSERT INTO scenarios (
    project_id, scenario_name, population, district_area, housing_target,
    green_space_target, carbon_target, transit_target, building_height,
    zoning_type, status, compliance_score, carbon_reduction,
    affordability_score, transit_score, green_space_score
) VALUES (
    1, 'Green Valley District', 50000, 12.00, 30.00,
    35.00, 25.00, 80.00, 12,
    'Mixed Use', 'PENDING_REVIEW', 94.00, 24.80,
    31.00, 82.00, 38.00
);

-- Seed Compliance Results for Demo Scenario
INSERT INTO compliance_results (scenario_id, rule_id, current_value, status, message) VALUES
(1, 1, 12.00, 'PASS', 'Building height of 12 floors is well within the 15-floor zone ceiling.'),
(1, 2, 38.00, 'PASS', 'Green space allocation of 38.0% exceeds the 30% statutory minimum.'),
(1, 3, 31.00, 'PASS', 'Affordable housing quota of 31.0% satisfies the 25% inclusionary mandate.'),
(1, 4, 4166.67, 'PASS', 'Population density is 4,166 people/km², compliant with the 6,000 max ceiling.'),
(1, 5, 82.00, 'PASS', 'Transit connectivity score of 82.0% surpasses the 75% target threshold.'),
(1, 6, 85.00, 'PASS', 'Mixed-use zoning compatibility is 85.0%, meeting urban diversification criteria.');

-- Seed Environmental Results for Demo Scenario
INSERT INTO environmental_results (scenario_id, baseline_carbon, proposed_carbon, carbon_reduction, green_space, heat_risk, renewable_energy_potential) VALUES
(1, 12500.00, 9400.00, 24.80, 38.00, 'Low', 72.00);

-- Seed Socioeconomic Results for Demo Scenario
INSERT INTO socioeconomic_results (scenario_id, affordability, transit_access, business_impact, job_creation_index, population_density) VALUES
(1, 31.00, 82.00, 14.00, 88.50, 4166.67);

-- Seed Agent Runs for Demo Scenario
INSERT INTO agent_runs (scenario_id, agent_name, status, result) VALUES
(1, 'Policy & Legal Agent', 'COMPLETED', 'Evaluated 6 municipal bylaws. Found 0 violations, 0 warnings. Compliance score: 94.0%.'),
(1, 'Spatial Layout Agent', 'COMPLETED', 'Allocated 38% green space, 35% residential, 15% commercial, 7% transit, 5% civic.'),
(1, 'Socio-Economic Agent', 'COMPLETED', 'Affordability index 31%, transit accessibility 82%, projected local business boost +14%.'),
(1, 'Environmental Impact Agent', 'COMPLETED', 'District carbon reduced by 24.8% (12,500 -> 9,400 tCO2/yr). Micro-climate heat risk rated Low.');

-- Seed Review Request for Demo Scenario
INSERT INTO review_requests (scenario_id, status, reviewer_comment, risk_level) VALUES
(1, 'PENDING_REVIEW', 'Proposal requires planner sign-off on mixed-use density transition and transit corridor allocation.', 'LOW');

-- Seed System Logs
INSERT INTO system_logs (scenario_id, agent_name, action, result, status) VALUES
(1, 'System', 'Ingested spatial & demographic parameters for Green Valley District', 'Initialized scenario context with 50,000 residents across 12 km²', 'INFO'),
(1, 'Policy & Legal Agent', 'Parsed municipal building codes & zoning constraints', 'Verified height limit <= 15 floors and inclusionary zoning quota', 'COMPLETED'),
(1, 'Spatial Layout Agent', 'Synthesized 2D parcel allocation & green corridor geometry', 'Constructed multi-modal grid with 38% protected green canopy', 'COMPLETED'),
(1, 'Socio-Economic Agent', 'Computed housing affordability and transit reach matrix', 'Simulated 15-minute city radius and local commerce stimulation (+14%)', 'COMPLETED'),
(1, 'Environmental Impact Agent', 'Calculated carbon abatement curve and urban heat index', 'Achieved 24.8% net carbon reduction; heat risk indexed as Low', 'COMPLETED'),
(1, 'Human Review Gate', 'Dispatched scenario to Human Review Center', 'Scenario routed to municipal planning board for final authorization', 'COMPLETED');
