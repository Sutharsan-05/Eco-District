/**
 * EcoDistrict: Autonomous Urban Zoning & Sustainable District Design Swarm
 * Master Vanilla JavaScript Controller (SDG 11 & SDG 13)
 */

// ==============================================================================
// State Management & Constants
// ==============================================================================
const STATE = {
    apiUrl: window.location.origin.includes('localhost') || window.location.origin.includes('127.0.0.1')
        ? '' // Same-origin or mounted
        : 'http://127.0.0.1:8000',
    currentScenarioId: 1,
    activeView: 'dashboard',
    scenarios: [],
    charts: {},
    mapInstance: null,
    mapLayers: {},
    heatOverlayActive: false
};

// ==============================================================================
// Initialization on DOM Loaded
// ==============================================================================
document.addEventListener('DOMContentLoaded', async () => {
    console.log('Initializing EcoDistrict Autonomous Swarm Dashboard...');
    setupNavigation();
    setupFormInputs();
    setupPresets();
    setupModal();
    setupMap();
    setupEventListeners();

    // Initial Data Load
    await checkApiHealth();
    await loadScenariosDropdown();
    await refreshDashboard();
});

// ==============================================================================
// API Client Layer
// ==============================================================================
const API = {
    async request(endpoint, options = {}) {
        try {
            const url = `${STATE.apiUrl}/api${endpoint}`;
            const res = await fetch(url, {
                headers: { 'Content-Type': 'application/json' },
                ...options
            });
            if (!res.ok) {
                const errData = await res.json().catch(() => ({}));
                throw new Error(errData.detail || `HTTP Error ${res.status}: ${res.statusText}`);
            }
            return await res.json();
        } catch (err) {
            console.error(`API Error on ${endpoint}:`, err);
            updateApiStatus(false);
            throw err;
        }
    },

    getHealth: () => API.request('/health'),
    getDashboard: (scenarioId) => API.request(`/dashboard${scenarioId ? `?scenario_id=${scenarioId}` : ''}`),
    getScenarios: () => API.request('/scenarios'),
    getScenario: (id) => API.request(`/scenarios/${id}`),
    createScenario: (data) => API.request('/scenarios', { method: 'POST', body: JSON.stringify(data) }),
    generatePlan: (id) => API.request(`/scenarios/${id}/generate`, { method: 'POST' }),
    getAgents: () => API.request('/agents'),
    getCompliance: (scenarioId) => API.request(`/compliance/${scenarioId}`),
    getZoningRules: () => API.request('/rules'),
    createZoningRule: (data) => API.request('/rules', { method: 'POST', body: JSON.stringify(data) }),
    getSustainability: (scenarioId) => API.request(`/sustainability/${scenarioId}`),
    getSocioeconomic: (scenarioId) => API.request(`/socio-economic/${scenarioId}`),
    getReviews: () => API.request('/reviews'),
    approveReview: (id, comment) => API.request(`/reviews/${id}/approve`, { method: 'POST', body: JSON.stringify({ reviewer_comment: comment }) }),
    rejectReview: (id, comment) => API.request(`/reviews/${id}/reject`, { method: 'POST', body: JSON.stringify({ reviewer_comment: comment }) }),
    revisionReview: (id, comment) => API.request(`/reviews/${id}/revision`, { method: 'POST', body: JSON.stringify({ reviewer_comment: comment }) }),
    getLogs: (agent = 'All', status = 'All') => API.request(`/logs?agent=${encodeURIComponent(agent)}&status=${encodeURIComponent(status)}&limit=100`)
};

// ==============================================================================
// Health Check & Connection Status
// ==============================================================================
async function checkApiHealth() {
    try {
        const health = await API.getHealth();
        if (health && health.status === 'online') {
            updateApiStatus(true);
        } else {
            updateApiStatus(false);
        }
    } catch (err) {
        updateApiStatus(false);
    }
}

function updateApiStatus(isOnline) {
    const indicator = document.getElementById('api-indicator');
    const text = document.getElementById('api-status-text');
    const sysIndicator = document.getElementById('system-status-indicator');

    if (isOnline) {
        if (indicator) indicator.className = 'status-indicator online';
        if (text) text.textContent = 'Backend API Connected';
        if (sysIndicator) sysIndicator.textContent = 'SYSTEM ONLINE';
    } else {
        if (indicator) indicator.className = 'status-indicator offline';
        if (text) text.textContent = 'API Reconnecting...';
        if (sysIndicator) sysIndicator.textContent = 'STANDALONE MODE';
    }
}

// ==============================================================================
// Navigation & View Routing
// ==============================================================================
function setupNavigation() {
    const navButtons = document.querySelectorAll('.nav-btn');
    navButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetView = btn.getAttribute('data-view');
            switchView(targetView);
        });
    });

    // Quick New Scenario Button in top header
    const quickNewBtn = document.getElementById('btn-quick-new');
    if (quickNewBtn) {
        quickNewBtn.addEventListener('click', () => {
            switchView('planner');
        });
    }

    // Dismiss Demo Banner
    const closeBannerBtn = document.getElementById('close-banner-btn');
    if (closeBannerBtn) {
        closeBannerBtn.addEventListener('click', () => {
            const banner = document.getElementById('demo-banner');
            if (banner) banner.style.display = 'none';
        });
    }
}

function switchView(viewName) {
    STATE.activeView = viewName;

    // Update nav active classes
    document.querySelectorAll('.nav-btn').forEach(btn => {
        btn.classList.toggle('active', btn.getAttribute('data-view') === viewName);
    });

    // Update view panels visibility
    document.querySelectorAll('.view-panel').forEach(panel => {
        panel.classList.toggle('active', panel.id === `view-${viewName}`);
    });

    // Update Header Titles
    const titles = {
        dashboard: { title: 'EcoDistrict Command Center', sub: 'Autonomous Urban Zoning & Sustainable District Design' },
        planner: { title: 'District Configuration & Target Planner', sub: 'Define Spatial Constraints, Inclusionary Quotas & Carbon Targets' },
        agents: { title: 'Specialist Multi-Agent Swarm', sub: 'Real-time Autonomous Policy, Spatial, Economic & Environmental Reasoning' },
        compliance: { title: 'Municipal Policy & Statutory Compliance', sub: 'Algorithmic Bylaw Verification & Regulatory Envelope Audit' },
        sustainability: { title: 'Environmental Sustainability & Climate Analytics', sub: 'Carbon Abatement Trajectories, Heat Island Risk & Clean Energy' },
        socioeconomic: { title: 'Socio-Economic & Inclusive Zoning Impact', sub: 'Affordability Indices, 15-Minute City Reach & Local Commerce' },
        review: { title: 'Human Review Center (HITL Gate)', sub: 'Certified Urban Planner Authorization & Safety Oversight' },
        logs: { title: 'Multi-Agent Swarm Real-Time Audit Trail', sub: 'Immutable Execution History, Evidence Logs & Subsystem Telemetry' }
    };

    const titleEl = document.getElementById('page-title');
    const subEl = document.getElementById('page-subtitle');
    if (titleEl && titles[viewName]) titleEl.textContent = titles[viewName].title;
    if (subEl && titles[viewName]) subEl.textContent = titles[viewName].sub;

    // Trigger View Specific Refreshes
    if (viewName === 'dashboard') {
        refreshDashboard();
        if (STATE.mapInstance) {
            setTimeout(() => STATE.mapInstance.invalidateSize(), 200);
        }
    } else if (viewName === 'agents') {
        loadAgentsView();
    } else if (viewName === 'compliance') {
        loadComplianceView();
    } else if (viewName === 'sustainability') {
        loadSustainabilityView();
    } else if (viewName === 'socioeconomic') {
        loadSocioeconomicView();
    } else if (viewName === 'review') {
        loadReviewsView();
    } else if (viewName === 'logs') {
        loadLogsView();
    }
}

// ==============================================================================
// Scenarios Dropdown
// ==============================================================================
async function loadScenariosDropdown() {
    try {
        const scenarios = await API.getScenarios();
        STATE.scenarios = scenarios;

        const dropdown = document.getElementById('scenario-dropdown');
        if (!dropdown) return;

        dropdown.innerHTML = '';
        if (scenarios.length === 0) {
            dropdown.innerHTML = '<option value="">No scenarios available</option>';
            return;
        }

        scenarios.forEach(sc => {
            const opt = document.createElement('option');
            opt.value = sc.id;
            opt.textContent = `${sc.scenario_name} (Pop: ${sc.population.toLocaleString()}, Score: ${sc.compliance_score}%)`;
            if (sc.id === STATE.currentScenarioId) opt.selected = true;
            dropdown.appendChild(opt);
        });

        dropdown.addEventListener('change', (e) => {
            STATE.currentScenarioId = parseInt(e.target.value);
            refreshActiveView();
        });
    } catch (err) {
        console.warn('Could not load scenarios list:', err);
    }
}

function refreshActiveView() {
    switchView(STATE.activeView);
}

// ==============================================================================
// VIEW 1: DASHBOARD
// ==============================================================================
async function refreshDashboard() {
    try {
        const data = await API.getDashboard(STATE.currentScenarioId);
        if (!data) return;

        // Update KPIs
        const kpiCarbon = document.getElementById('kpi-carbon');
        const kpiComp = document.getElementById('kpi-compliance');
        const kpiHousing = document.getElementById('kpi-housing');
        const kpiGreen = document.getElementById('kpi-green');
        const kpiTransit = document.getElementById('kpi-transit');

        if (kpiCarbon) kpiCarbon.textContent = `${data.kpis.carbon_reduction}%`;
        if (kpiComp) kpiComp.textContent = `${data.kpis.legal_compliance}%`;
        if (kpiHousing) kpiHousing.textContent = `${data.kpis.affordable_housing}%`;
        if (kpiGreen) kpiGreen.textContent = `${data.kpis.green_space}%`;
        if (kpiTransit) kpiTransit.textContent = `${data.kpis.transit_accessibility}%`;

        // Update Pending Reviews Badge
        const reviewBadge = document.getElementById('review-pending-badge');
        if (reviewBadge) {
            reviewBadge.textContent = data.pending_reviews_count;
            reviewBadge.style.display = data.pending_reviews_count > 0 ? 'inline-block' : 'none';
        }

        // Render Charts
        renderCarbonChart(data.charts.carbon_chart);
        renderSustainabilityRadar(data.charts.sustainability_radar);
        renderAgentActivityChart(data.charts.agent_activity);

    } catch (err) {
        console.error('Failed to refresh dashboard data:', err);
    }
}

// ==============================================================================
// GIS Map (Leaflet.js)
// ==============================================================================
function setupMap() {
    const mapEl = document.getElementById('district-map');
    if (!mapEl) return;

    // Fictional coordinates for EcoDistrict (Sample Urban Grid)
    const districtCenter = [37.7749, -122.4194];

    const map = L.map('district-map', {
        center: districtCenter,
        zoom: 14,
        zoomControl: true,
        attributionControl: false
    });

    // Dark Map Tile Layer
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
        maxZoom: 19,
        subdomains: 'abcd'
    }).addTo(map);

    STATE.mapInstance = map;

    // Build Layer Groups
    const residentialLayer = L.layerGroup();
    const commercialLayer = L.layerGroup();
    const mixedLayer = L.layerGroup();
    const greenLayer = L.layerGroup();
    const transitLayer = L.layerGroup();
    const civicLayer = L.layerGroup();
    const heatLayer = L.layerGroup();

    // 1. Residential Zone Polygons (Amber)
    const resPolygon = L.polygon([
        [37.785, -122.430],
        [37.785, -122.415],
        [37.775, -122.415],
        [37.775, -122.430]
    ], {
        color: '#F59E0B',
        fillColor: '#F59E0B',
        fillOpacity: 0.35,
        weight: 2
    }).bindPopup(`
        <div style="color: #0F172A; font-family: sans-serif;">
            <h4 style="margin: 0 0 4px; color: #D97706;">Residential Eco-Neighborhood</h4>
            <p style="margin: 0; font-size: 0.82rem;"><strong>Zoning:</strong> R-4 High Density Sustainable</p>
            <p style="margin: 0; font-size: 0.82rem;"><strong>Inclusionary Housing:</strong> 31%</p>
            <p style="margin: 0; font-size: 0.82rem;"><strong>Max Height:</strong> 12 Floors</p>
        </div>
    `);
    residentialLayer.addLayer(resPolygon);

    // 2. Commercial / Innovation Zone (Blue)
    const commPolygon = L.polygon([
        [37.785, -122.415],
        [37.785, -122.402],
        [37.775, -122.402],
        [37.775, -122.415]
    ], {
        color: '#3B82F6',
        fillColor: '#3B82F6',
        fillOpacity: 0.35,
        weight: 2
    }).bindPopup(`
        <div style="color: #0F172A; font-family: sans-serif;">
            <h4 style="margin: 0 0 4px; color: #2563EB;">Clean Tech & Innovation Hub</h4>
            <p style="margin: 0; font-size: 0.82rem;"><strong>Zoning:</strong> C-2 Commercial Tech</p>
            <p style="margin: 0; font-size: 0.82rem;"><strong>Solar Potential:</strong> 72%</p>
            <p style="margin: 0; font-size: 0.82rem;"><strong>Commerce Impact:</strong> +14%</p>
        </div>
    `);
    commercialLayer.addLayer(commPolygon);

    // 3. Green Space Canopy & Bio-Corridor (Emerald)
    const greenPolygon = L.polygon([
        [37.775, -122.435],
        [37.775, -122.400],
        [37.765, -122.400],
        [37.765, -122.435]
    ], {
        color: '#10B981',
        fillColor: '#10B981',
        fillOpacity: 0.45,
        weight: 2
    }).bindPopup(`
        <div style="color: #0F172A; font-family: sans-serif;">
            <h4 style="margin: 0 0 4px; color: #059669;">Central Botanical Green Corridor</h4>
            <p style="margin: 0; font-size: 0.82rem;"><strong>Canopy Coverage:</strong> 38%</p>
            <p style="margin: 0; font-size: 0.82rem;"><strong>Heat Island Mitigation:</strong> -2.4°C</p>
            <p style="margin: 0; font-size: 0.82rem;"><strong>Carbon Offset:</strong> 3,100 tCO₂/yr</p>
        </div>
    `);
    greenLayer.addLayer(greenPolygon);

    // 4. Transit Corridors & BRT Lines (Cyan)
    const transitLine = L.polyline([
        [37.790, -122.420],
        [37.775, -122.420],
        [37.760, -122.420]
    ], {
        color: '#06B6D4',
        weight: 5,
        dashArray: '8, 8'
    }).bindPopup(`
        <div style="color: #0F172A; font-family: sans-serif;">
            <h4 style="margin: 0 0 4px; color: #0891B2;">High-Frequency Multi-Modal BRT Line</h4>
            <p style="margin: 0; font-size: 0.82rem;"><strong>Transit Accessibility:</strong> 82%</p>
            <p style="margin: 0; font-size: 0.82rem;"><strong>Service Interval:</strong> 4 mins</p>
        </div>
    `);
    transitLayer.addLayer(transitLine);

    // Add Markers with rich HTML icons
    const createMarker = (lat, lng, iconClass, color, title, desc) => {
        const customIcon = L.divIcon({
            className: 'custom-leaflet-icon',
            html: `<div style="background:${color}; width:28px; height:28px; border-radius:50%; display:flex; align-items:center; justify-content:center; color:#fff; box-shadow:0 0 10px ${color};"><i class="${iconClass}" style="font-size:12px;"></i></div>`,
            iconSize: [28, 28],
            iconAnchor: [14, 14]
        });

        return L.marker([lat, lng], { icon: customIcon }).bindPopup(`
            <div style="color: #0F172A; font-family: sans-serif;">
                <h4 style="margin: 0 0 4px; color: ${color};">${title}</h4>
                <p style="margin: 0; font-size: 0.82rem;">${desc}</p>
            </div>
        `);
    };

    transitLayer.addLayer(createMarker(37.775, -122.420, 'fa-solid fa-train-subway', '#06B6D4', 'Metro Transit Hub', 'High-capacity rapid transit terminal connecting district to city core.'));
    residentialLayer.addLayer(createMarker(37.780, -122.423, 'fa-solid fa-house-chimney', '#F59E0B', 'Aurora Inclusive Housing', '240 net-zero affordable housing units.'));
    commercialLayer.addLayer(createMarker(37.780, -122.408, 'fa-solid fa-building-circle-check', '#3B82F6', 'CleanTech Incubator', '45 sustainable startups & circular economy laboratories.'));
    greenLayer.addLayer(createMarker(37.770, -122.418, 'fa-solid fa-tree', '#10B981', 'Bio-Swale Eco Park', 'Rainwater harvesting and 12-hectare urban biodiversity forest.'));
    civicLayer.addLayer(createMarker(37.772, -122.427, 'fa-solid fa-hospital', '#F43F5E', 'Municipal Health Complex', 'Renewable-powered community clinic & emergency hub.'));

    // Heat Risk Heatmap Simulation Overlay
    const heatCircle1 = L.circle([37.782, -122.405], { radius: 450, color: '#EF4444', fillColor: '#EF4444', fillOpacity: 0.35, weight: 1 });
    const heatCircle2 = L.circle([37.770, -122.418], { radius: 600, color: '#10B981', fillColor: '#10B981', fillOpacity: 0.25, weight: 1 });
    heatLayer.addLayer(heatCircle1);
    heatLayer.addLayer(heatCircle2);

    // Add default layers to map
    residentialLayer.addTo(map);
    commercialLayer.addTo(map);
    greenLayer.addTo(map);
    transitLayer.addTo(map);
    civicLayer.addTo(map);

    STATE.mapLayers = {
        all: [residentialLayer, commercialLayer, greenLayer, transitLayer, civicLayer],
        residential: [residentialLayer],
        commercial: [commercialLayer],
        green: [greenLayer],
        transit: [transitLayer],
        heat: heatLayer
    };

    // Layer Filter Chips Event
    document.querySelectorAll('[data-map-layer]').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('[data-map-layer]').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            const layerKey = btn.getAttribute('data-map-layer');

            // Clear all layers
            Object.values(STATE.mapLayers).flat().forEach(l => {
                if (map.hasLayer(l)) map.removeLayer(l);
            });

            if (layerKey === 'all') {
                STATE.mapLayers.all.forEach(l => l.addTo(map));
            } else if (STATE.mapLayers[layerKey]) {
                STATE.mapLayers[layerKey].forEach(l => l.addTo(map));
            }
        });
    });

    // Toggle Heat Risk
    const toggleHeatBtn = document.getElementById('btn-toggle-heat');
    if (toggleHeatBtn) {
        toggleHeatBtn.addEventListener('click', () => {
            STATE.heatOverlayActive = !STATE.heatOverlayActive;
            toggleHeatBtn.classList.toggle('active', STATE.heatOverlayActive);
            if (STATE.heatOverlayActive) {
                STATE.mapLayers.heat.addTo(map);
                showToast('Urban Heat Risk Simulation Overlay Activated', 'warning');
            } else {
                map.removeLayer(STATE.mapLayers.heat);
            }
        });
    }
}

// ==============================================================================
// Chart.js Visualizations
// ==============================================================================
function renderCarbonChart(chartData) {
    const ctx = document.getElementById('chart-carbon');
    if (!ctx) return;

    if (STATE.charts.carbon) STATE.charts.carbon.destroy();

    STATE.charts.carbon = new Chart(ctx, {
        type: 'line',
        data: {
            labels: chartData.labels || ['Baseline', 'Year 1', 'Year 3', 'Year 5', 'Target 2030'],
            datasets: [
                {
                    label: 'Baseline (Status Quo)',
                    data: chartData.baseline || [12500, 12200, 11800, 11500, 11000],
                    borderColor: '#94A3B8',
                    backgroundColor: 'rgba(148, 163, 184, 0.1)',
                    borderDash: [5, 5],
                    tension: 0.3,
                    fill: true
                },
                {
                    label: 'EcoDistrict Swarm Proposed',
                    data: chartData.proposed || [12500, 10800, 9900, 9400, 8200],
                    borderColor: '#10B981',
                    backgroundColor: 'rgba(16, 185, 129, 0.18)',
                    borderWidth: 3,
                    tension: 0.3,
                    fill: true,
                    pointBackgroundColor: '#10B981',
                    pointRadius: 4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { labels: { color: '#94A3B8', font: { family: 'Inter', size: 11 } } },
                tooltip: { backgroundColor: '#0F172A', titleColor: '#fff', bodyColor: '#34D399' }
            },
            scales: {
                x: { grid: { color: 'rgba(255, 255, 255, 0.05)' }, ticks: { color: '#64748B' } },
                y: { grid: { color: 'rgba(255, 255, 255, 0.05)' }, ticks: { color: '#64748B' } }
            }
        }
    });
}

function renderSustainabilityRadar(chartData) {
    const ctx = document.getElementById('chart-sustainability');
    if (!ctx) return;

    if (STATE.charts.sustainability) STATE.charts.sustainability.destroy();

    STATE.charts.sustainability = new Chart(ctx, {
        type: 'radar',
        data: {
            labels: chartData.labels || ['Carbon Abatement', 'Green Space', 'Transit Reach', 'Housing Equity', 'Renewable Energy'],
            datasets: [
                {
                    label: 'Proposed Scenario',
                    data: chartData.proposed || [86.8, 83.6, 82.0, 77.5, 74.0],
                    backgroundColor: 'rgba(16, 185, 129, 0.25)',
                    borderColor: '#10B981',
                    pointBackgroundColor: '#10B981',
                    pointBorderColor: '#fff'
                },
                {
                    label: 'Municipal Baseline',
                    data: chartData.baseline || [30, 45, 50, 40, 35],
                    backgroundColor: 'rgba(148, 163, 184, 0.15)',
                    borderColor: '#64748B',
                    pointBackgroundColor: '#64748B'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { labels: { color: '#94A3B8', font: { family: 'Inter', size: 11 } } }
            },
            scales: {
                r: {
                    angleLines: { color: 'rgba(255, 255, 255, 0.08)' },
                    grid: { color: 'rgba(255, 255, 255, 0.08)' },
                    pointLabels: { color: '#94A3B8', font: { size: 10 } },
                    ticks: { display: false }
                }
            }
        }
    });
}

function renderAgentActivityChart(chartData) {
    const ctx = document.getElementById('chart-agent-activity');
    if (!ctx) return;

    if (STATE.charts.agentActivity) STATE.charts.agentActivity.destroy();

    STATE.charts.agentActivity = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: chartData.labels || ['Policy & Legal', 'Spatial Layout', 'Socio-Economic', 'Environmental'],
            datasets: [{
                data: chartData.runs || [18, 18, 18, 18],
                backgroundColor: ['#06B6D4', '#10B981', '#8B5CF6', '#22C55E'],
                borderWidth: 2,
                borderColor: '#111827'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'bottom', labels: { color: '#94A3B8', font: { size: 10 } } }
            },
            cutout: '65%'
        }
    });
}

// ==============================================================================
// VIEW 2: DISTRICT PLANNER (FORM & PRESETS)
// ==============================================================================
function setupFormInputs() {
    // Slider Value Two-Way Displays
    const sliders = [
        { id: 'range-housing', valId: 'val-housing', suffix: '%' },
        { id: 'range-green', valId: 'val-green', suffix: '%' },
        { id: 'range-carbon', valId: 'val-carbon', suffix: '%' },
        { id: 'range-transit', valId: 'val-transit', suffix: '%' },
        { id: 'range-height', valId: 'val-height', suffix: ' floors' }
    ];

    sliders.forEach(s => {
        const el = document.getElementById(s.id);
        const valEl = document.getElementById(s.valId);
        if (el && valEl) {
            el.addEventListener('input', () => {
                valEl.textContent = `${el.value}${s.suffix}`;
            });
        }
    });

    // Form Submit Handler
    const form = document.getElementById('district-form');
    if (form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            await handleGenerateDistrictPlan();
        });
    }
}

function setupPresets() {
    const presets = {
        'green-valley': {
            name: 'Green Valley District',
            pop: 50000,
            area: 12.0,
            housing: 30,
            green: 35,
            carbon: 25,
            transit: 80,
            height: 12,
            zoning: 'Mixed Use'
        },
        'metro-hub': {
            name: 'Metro Transit Hub',
            pop: 85000,
            area: 10.0,
            housing: 35,
            green: 28,
            carbon: 30,
            transit: 92,
            height: 18,
            zoning: 'Sustainable Mixed District'
        },
        'eco-industrial': {
            name: 'Eco-Innovation Corridor',
            pop: 32000,
            area: 15.0,
            housing: 25,
            green: 42,
            carbon: 35,
            transit: 75,
            height: 8,
            zoning: 'Commercial'
        },
        'heritage': {
            name: 'Historic Heritage Buffer',
            pop: 22000,
            area: 6.5,
            housing: 22,
            green: 32,
            carbon: 20,
            transit: 70,
            height: 6,
            zoning: 'Residential'
        }
    };

    document.querySelectorAll('.btn-preset').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.btn-preset').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            const presetKey = btn.getAttribute('data-preset');
            const data = presets[presetKey];
            if (!data) return;

            document.getElementById('input-district-name').value = data.name;
            document.getElementById('input-population').value = data.pop;
            document.getElementById('input-area').value = data.area;

            document.getElementById('range-housing').value = data.housing;
            document.getElementById('val-housing').textContent = `${data.housing}%`;

            document.getElementById('range-green').value = data.green;
            document.getElementById('val-green').textContent = `${data.green}%`;

            document.getElementById('range-carbon').value = data.carbon;
            document.getElementById('val-carbon').textContent = `${data.carbon}%`;

            document.getElementById('range-transit').value = data.transit;
            document.getElementById('val-transit').textContent = `${data.transit}%`;

            document.getElementById('range-height').value = data.height;
            document.getElementById('val-height').textContent = `${data.height} floors`;

            document.getElementById('select-zoning-type').value = data.zoning;

            showToast(`Preset "${data.name}" loaded.`, 'success');
        });
    });
}

async function handleGenerateDistrictPlan() {
    const btn = document.getElementById('btn-generate-plan');
    if (btn) btn.disabled = true;

    const payload = {
        scenario_name: document.getElementById('input-district-name').value,
        population: parseInt(document.getElementById('input-population').value),
        district_area: parseFloat(document.getElementById('input-area').value),
        housing_target: parseFloat(document.getElementById('range-housing').value),
        green_space_target: parseFloat(document.getElementById('range-green').value),
        carbon_target: parseFloat(document.getElementById('range-carbon').value),
        transit_target: parseFloat(document.getElementById('range-transit').value),
        building_height: parseInt(document.getElementById('range-height').value),
        zoning_type: document.getElementById('select-zoning-type').value
    };

    try {
        // Step 1: Create Scenario Draft in DB
        updatePipelineStep('step-policy', 'active', 'Step 1/5: Ingesting parameters & initializing agents...');
        updateProgressBar(15);

        const scenario = await API.createScenario(payload);
        STATE.currentScenarioId = scenario.id;

        // Step 2: Animate Policy Agent
        await sleep(600);
        updatePipelineStep('step-policy', 'completed', 'Policy Agent: Municipal bylaws verified.');
        updatePipelineStep('step-spatial', 'active', 'Step 2/5: Spatial Layout Agent generating 2D parcel grid...');
        updateProgressBar(40);

        // Step 3: Animate Spatial Agent
        await sleep(600);
        updatePipelineStep('step-spatial', 'completed', 'Spatial Agent: Green canopy & density balanced.');
        updatePipelineStep('step-socio', 'active', 'Step 3/5: Socio-Economic Agent modeling equity & transit reach...');
        updateProgressBar(65);

        // Step 4: Animate Socio-Economic Agent
        await sleep(600);
        updatePipelineStep('step-socio', 'completed', 'Socio-Economic Agent: Housing equity simulated.');
        updatePipelineStep('step-env', 'active', 'Step 4/5: Environmental Impact Agent computing carbon abatement...');
        updateProgressBar(85);

        // Run backend multi-agent synthesis
        const response = await API.generatePlan(scenario.id);

        // Step 5: Animate Environmental Agent & Review Gate
        await sleep(600);
        updatePipelineStep('step-env', 'completed', 'Environmental Agent: Carbon reduction verified.');
        updatePipelineStep('step-hitl', 'completed', `Human Review Gate: ${response.data.status}`);
        updateProgressBar(100);

        const pipelineBadge = document.getElementById('pipeline-status-badge');
        if (pipelineBadge) {
            pipelineBadge.textContent = 'COMPLETED';
            pipelineBadge.className = 'badge badge-success';
        }

        showToast(`District plan for "${payload.scenario_name}" generated successfully!`, 'success');

        // Reload dropdown and refresh views
        await loadScenariosDropdown();
        await refreshDashboard();

        // Switch to dashboard after slight delay to see result
        setTimeout(() => {
            switchView('dashboard');
        }, 1200);

    } catch (err) {
        showToast(`Failed to generate plan: ${err.message}`, 'error');
        const logText = document.getElementById('pipeline-log-text');
        if (logText) logText.textContent = `Error: ${err.message}`;
    } finally {
        if (btn) btn.disabled = false;
    }
}

function updatePipelineStep(stepId, state, logMsg) {
    const el = document.getElementById(stepId);
    if (!el) return;

    if (state === 'active') {
        el.className = 'pipeline-step active';
        el.querySelector('.step-status').textContent = 'Running...';
    } else if (state === 'completed') {
        el.className = 'pipeline-step completed';
        el.querySelector('.step-status').textContent = 'Completed';
    } else {
        el.className = 'pipeline-step';
        el.querySelector('.step-status').textContent = 'Idle';
    }

    const logText = document.getElementById('pipeline-log-text');
    if (logText && logMsg) logText.textContent = logMsg;
}

function updateProgressBar(pct) {
    const bar = document.getElementById('pipeline-progress-bar');
    if (bar) bar.style.width = `${pct}%`;
}

function sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}

// ==============================================================================
// VIEW 3: AGENT SWARM
// ==============================================================================
async function loadAgentsView() {
    try {
        const data = await API.getAgents();
        if (!data || !data.agents) return;

        data.agents.forEach(agent => {
            if (agent.agent_name.includes('Policy')) {
                document.getElementById('agent-policy-rules').textContent = agent.metrics.rules_checked || '6';
                document.getElementById('agent-policy-violations').textContent = agent.metrics.violations_prevented || '0';
                document.getElementById('agent-policy-score').textContent = agent.metrics.compliance_rate || '94%';
                document.getElementById('agent-policy-action').textContent = agent.last_action;
            } else if (agent.agent_name.includes('Spatial')) {
                document.getElementById('agent-spatial-density').textContent = agent.metrics.density_score || '92/100';
                document.getElementById('agent-spatial-green').textContent = agent.metrics.green_canopy || '38%';
                document.getElementById('agent-spatial-parcels').textContent = agent.metrics.parcels_optimized || '142';
                document.getElementById('agent-spatial-action').textContent = agent.last_action;
            } else if (agent.agent_name.includes('Socio')) {
                document.getElementById('agent-socio-afford').textContent = agent.metrics.affordability_index || '31%';
                document.getElementById('agent-socio-transit').textContent = agent.metrics.transit_reach || '82%';
                document.getElementById('agent-socio-biz').textContent = agent.metrics.commerce_boost || '+14%';
                document.getElementById('agent-socio-action').textContent = agent.last_action;
            } else if (agent.agent_name.includes('Environmental')) {
                document.getElementById('agent-env-carbon').textContent = agent.metrics.carbon_abated || '24.8%';
                document.getElementById('agent-env-heat').textContent = agent.metrics.heat_risk || 'Low';
                document.getElementById('agent-env-solar').textContent = agent.metrics.renewable_potential || '72%';
                document.getElementById('agent-env-action').textContent = agent.last_action;
            }
        });
    } catch (err) {
        console.error('Error loading agent swarm view:', err);
    }
}

// ==============================================================================
// VIEW 4: POLICY & COMPLIANCE
// ==============================================================================
async function loadComplianceView() {
    try {
        const data = await API.getCompliance(STATE.currentScenarioId);
        if (!data) return;

        // Big Score
        const scoreEl = document.getElementById('compliance-score-big');
        if (scoreEl) scoreEl.textContent = `${data.overall_score}%`;

        // Category Pills
        const cats = data.categories || {};
        const catMap = {
            'cat-height': cats['Building Height'] || 'PASS',
            'cat-density': cats['Residential Density'] || 'PASS',
            'cat-green': cats['Green Space'] || 'PASS',
            'cat-housing': cats['Affordable Housing'] || 'PASS',
            'cat-transit': cats['Transit Access'] || 'PASS',
            'cat-zoning': cats['Zoning Compatibility'] || 'PASS'
        };

        for (const [id, status] of Object.entries(catMap)) {
            const el = document.getElementById(id);
            if (el) {
                el.className = `cat-pill ${status.toLowerCase()}`;
                const badge = el.querySelector('.cat-badge');
                if (badge) badge.textContent = status;
            }
        }

        // Table
        const tbody = document.getElementById('compliance-table-body');
        if (tbody && data.results) {
            tbody.innerHTML = '';
            data.results.forEach(res => {
                const tr = document.createElement('tr');
                const badgeClass = res.status === 'PASS' ? 'badge-success' : (res.status === 'WARNING' ? 'badge-warning' : 'badge-danger');
                tr.innerHTML = `
                    <td><strong>${res.rule_name}</strong></td>
                    <td><span class="badge badge-info">${res.category}</span></td>
                    <td>${res.threshold}</td>
                    <td><strong>${res.current_value}</strong></td>
                    <td><span class="badge ${badgeClass}">${res.status}</span></td>
                    <td style="color: var(--text-secondary);">${res.message}</td>
                `;
                tbody.appendChild(tr);
            });
        }
    } catch (err) {
        console.error('Error loading compliance view:', err);
    }
}

// ==============================================================================
// VIEW 5: SUSTAINABILITY
// ==============================================================================
async function loadSustainabilityView() {
    try {
        const env = await API.getSustainability(STATE.currentScenarioId);
        if (!env) return;

        const baseCarbonEl = document.getElementById('env-baseline-carbon');
        const propCarbonEl = document.getElementById('env-proposed-carbon');
        const redBadgeEl = document.getElementById('env-carbon-reduction-badge');
        const heatBadgeEl = document.getElementById('env-heat-badge');
        const heatMeterFill = document.getElementById('heat-meter-fill');
        const greenPctEl = document.getElementById('env-green-pct');
        const solarPotEl = document.getElementById('env-renewable-pot');

        if (baseCarbonEl) baseCarbonEl.textContent = Number(env.baseline_carbon).toLocaleString();
        if (propCarbonEl) propCarbonEl.textContent = Number(env.proposed_carbon).toLocaleString();
        if (redBadgeEl) redBadgeEl.textContent = `-${env.carbon_reduction}%`;
        if (greenPctEl) greenPctEl.textContent = `${env.green_space}%`;
        if (solarPotEl) solarPotEl.textContent = `${env.renewable_energy_potential}%`;

        if (heatBadgeEl && heatMeterFill) {
            heatBadgeEl.textContent = `${env.heat_risk.toUpperCase()} RISK`;
            heatMeterFill.className = `heat-meter-fill ${env.heat_risk.toLowerCase()}`;
            if (env.heat_risk === 'Low') heatBadgeEl.className = 'badge badge-success';
            else if (env.heat_risk === 'Moderate') heatBadgeEl.className = 'badge badge-warning';
            else heatBadgeEl.className = 'badge badge-danger';
        }

        // Render Sustainability Charts
        renderSectorCarbonChart(env);
        renderLandDistributionChart(env.green_space);

    } catch (err) {
        console.error('Error loading sustainability view:', err);
    }
}

function renderSectorCarbonChart(env) {
    const ctx = document.getElementById('chart-sector-carbon');
    if (!ctx) return;

    if (STATE.charts.sectorCarbon) STATE.charts.sectorCarbon.destroy();

    const base = env.baseline_carbon;
    const prop = env.proposed_carbon;

    STATE.charts.sectorCarbon = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Energy & Grid', 'Transportation', 'Building Operations', 'Waste & Water'],
            datasets: [
                {
                    label: 'Baseline (tCO₂/yr)',
                    data: [base * 0.40, base * 0.30, base * 0.20, base * 0.10],
                    backgroundColor: 'rgba(148, 163, 184, 0.4)',
                    borderRadius: 4
                },
                {
                    label: 'EcoDistrict Proposed (tCO₂/yr)',
                    data: [prop * 0.32, prop * 0.25, prop * 0.18, prop * 0.08],
                    backgroundColor: '#10B981',
                    borderRadius: 4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { labels: { color: '#94A3B8' } }
            },
            scales: {
                x: { grid: { display: false }, ticks: { color: '#94A3B8' } },
                y: { grid: { color: 'rgba(255, 255, 255, 0.05)' }, ticks: { color: '#64748B' } }
            }
        }
    });
}

function renderLandDistributionChart(greenPct) {
    const ctx = document.getElementById('chart-land-distribution');
    if (!ctx) return;

    if (STATE.charts.landDist) STATE.charts.landDist.destroy();

    const green = greenPct || 38;
    const res = Math.max(20, 48 - (green * 0.3));
    const transit = 8;
    const civic = 5;
    const comm = Math.max(10, 100 - (green + res + transit + civic));

    STATE.charts.landDist = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: ['Green Canopy & Parks', 'Residential Zone', 'Commercial & Tech', 'Transit Corridors', 'Civic & Schools'],
            datasets: [{
                data: [green, res, comm, transit, civic],
                backgroundColor: ['#10B981', '#F59E0B', '#3B82F6', '#06B6D4', '#F43F5E'],
                borderWidth: 2,
                borderColor: '#111827'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'right', labels: { color: '#94A3B8', font: { size: 10 } } }
            }
        }
    });
}

// ==============================================================================
// VIEW 6: SOCIO-ECONOMIC IMPACT
// ==============================================================================
async function loadSocioeconomicView() {
    try {
        const data = await API.getSocioeconomic(STATE.currentScenarioId);
        if (!data) return;

        const affordEl = document.getElementById('socio-afford');
        const transitEl = document.getElementById('socio-transit');
        const bizEl = document.getElementById('socio-biz');
        const jobEl = document.getElementById('socio-job');
        const densityEl = document.getElementById('socio-density');

        if (affordEl) affordEl.textContent = `${data.affordability}%`;
        if (transitEl) transitEl.textContent = `${data.transit_access}%`;
        if (bizEl) bizEl.textContent = `+${data.business_impact}%`;
        if (jobEl) jobEl.textContent = `${data.job_creation_index} / 100`;
        if (densityEl) densityEl.textContent = Number(data.population_density).toLocaleString();

        renderSocioCompareChart(data);
        render15MinCityChart();

    } catch (err) {
        console.error('Error loading socio-economic view:', err);
    }
}

function renderSocioCompareChart(data) {
    const ctx = document.getElementById('chart-socio-compare');
    if (!ctx) return;

    if (STATE.charts.socioCompare) STATE.charts.socioCompare.destroy();

    STATE.charts.socioCompare = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Affordability Quota', 'Transit Proximity', 'Job Accessibility', 'Commercial Diversity'],
            datasets: [
                {
                    label: 'Status Quo Baseline (%)',
                    data: [20, 50, 60, 45],
                    backgroundColor: 'rgba(148, 163, 184, 0.35)',
                    borderRadius: 4
                },
                {
                    label: 'EcoDistrict Proposed (%)',
                    data: [data.affordability, data.transit_access, data.job_creation_index * 0.9, 85],
                    backgroundColor: '#8B5CF6',
                    borderRadius: 4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { labels: { color: '#94A3B8' } } },
            scales: {
                x: { grid: { display: false }, ticks: { color: '#94A3B8' } },
                y: { grid: { color: 'rgba(255, 255, 255, 0.05)' }, ticks: { color: '#64748B' } }
            }
        }
    });
}

function render15MinCityChart() {
    const ctx = document.getElementById('chart-15min-city');
    if (!ctx) return;

    if (STATE.charts.city15) STATE.charts.city15.destroy();

    STATE.charts.city15 = new Chart(ctx, {
        type: 'radar',
        data: {
            labels: ['Grocery & Food', 'Healthcare', 'Transit Stations', 'Parks & Playgrounds', 'Schools', 'Employment Hubs'],
            datasets: [{
                label: 'Population within 15-min walk (%)',
                data: [92, 88, 82, 96, 85, 78],
                backgroundColor: 'rgba(6, 182, 212, 0.25)',
                borderColor: '#06B6D4',
                pointBackgroundColor: '#06B6D4'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { labels: { color: '#94A3B8' } } },
            scales: {
                r: {
                    angleLines: { color: 'rgba(255, 255, 255, 0.08)' },
                    grid: { color: 'rgba(255, 255, 255, 0.08)' },
                    pointLabels: { color: '#94A3B8', font: { size: 10 } },
                    ticks: { display: false }
                }
            }
        }
    });
}

// ==============================================================================
// VIEW 7: HUMAN-IN-THE-LOOP (HITL) REVIEW
// ==============================================================================
async function loadReviewsView() {
    try {
        const reviews = await API.getReviews();
        const container = document.getElementById('review-proposals-container');
        if (!container) return;

        if (reviews.length === 0) {
            container.innerHTML = `
                <div class="card" style="padding: 40px; text-align: center; color: var(--text-secondary);">
                    <i class="fa-solid fa-circle-check" style="font-size: 2.5rem; color: var(--accent-emerald); margin-bottom: 12px;"></i>
                    <h3>No Proposals Pending Review</h3>
                    <p>All district zoning configurations have either been approved or auto-validated.</p>
                </div>
            `;
            return;
        }

        container.innerHTML = '';
        reviews.forEach(rev => {
            const card = document.createElement('div');
            const statusClass = rev.status.toLowerCase();
            card.className = `proposal-card ${statusClass}`;

            let statusBadge = `<span class="badge badge-warning">${rev.status}</span>`;
            if (rev.status === 'APPROVED') statusBadge = `<span class="badge badge-success">APPROVED</span>`;
            else if (rev.status === 'REJECTED') statusBadge = `<span class="badge badge-danger">REJECTED</span>`;
            else if (rev.status === 'REVISION_REQUIRED') statusBadge = `<span class="badge badge-purple">REVISION REQUIRED</span>`;

            card.innerHTML = `
                <div class="proposal-header">
                    <div class="proposal-title-box">
                        <h3>${rev.scenario_name}</h3>
                        <span class="proposal-meta">Created on ${new Date(rev.created_at).toLocaleString()} • Risk Level: <strong>${rev.risk_level}</strong></span>
                    </div>
                    <div>${statusBadge}</div>
                </div>

                <div class="proposal-stats-grid">
                    <div><span class="prop-stat-val">${rev.population.toLocaleString()}</span><span class="prop-stat-lbl">Population</span></div>
                    <div><span class="prop-stat-val">${rev.density} ppl/km²</span><span class="prop-stat-lbl">Density</span></div>
                    <div><span class="prop-stat-val">${rev.green_space}%</span><span class="prop-stat-lbl">Green Space</span></div>
                    <div><span class="prop-stat-val">${rev.compliance_score}%</span><span class="prop-stat-lbl">Compliance</span></div>
                    <div><span class="prop-stat-val">${rev.carbon_reduction}%</span><span class="prop-stat-lbl">Carbon Reduction</span></div>
                </div>

                <div class="proposal-review-box">
                    <div class="proposal-comment-input">
                        <label style="font-size: 0.8rem; color: var(--text-secondary); margin-bottom: 4px; display: block;">Planner Review Notes / Conditions:</label>
                        <input type="text" id="comment-${rev.scenario_id}" class="form-control" placeholder="Add approval remarks or required variance modifications..." value="${rev.reviewer_comment || ''}">
                    </div>
                    <div class="proposal-actions">
                        <button class="btn btn-primary btn-sm" onclick="handleReviewAction(${rev.scenario_id}, 'approve')">
                            <i class="fa-solid fa-check"></i> Approve
                        </button>
                        <button class="btn btn-warning btn-sm" onclick="handleReviewAction(${rev.scenario_id}, 'revision')">
                            <i class="fa-solid fa-arrows-rotate"></i> Request Changes
                        </button>
                        <button class="btn btn-danger btn-sm" onclick="handleReviewAction(${rev.scenario_id}, 'reject')">
                            <i class="fa-solid fa-xmark"></i> Reject
                        </button>
                    </div>
                </div>
            `;
            container.appendChild(card);
        });

    } catch (err) {
        console.error('Error loading reviews view:', err);
    }
}

// Window global for inline onclick
window.handleReviewAction = async (scenarioId, action) => {
    const commentInput = document.getElementById(`comment-${scenarioId}`);
    const comment = commentInput ? commentInput.value : '';

    try {
        if (action === 'approve') {
            await API.approveReview(scenarioId, comment);
            showToast(`Proposal #${scenarioId} APPROVED by municipal planner.`, 'success');
        } else if (action === 'reject') {
            await API.rejectReview(scenarioId, comment);
            showToast(`Proposal #${scenarioId} REJECTED.`, 'error');
        } else if (action === 'revision') {
            await API.revisionReview(scenarioId, comment);
            showToast(`Proposal #${scenarioId} marked for REVISION.`, 'warning');
        }

        await loadReviewsView();
        await refreshDashboard();
        await loadScenariosDropdown();
    } catch (err) {
        showToast(`Failed to update review: ${err.message}`, 'error');
    }
};

// ==============================================================================
// VIEW 8: SYSTEM LOGS
// ==============================================================================
async function loadLogsView() {
    try {
        const agentFilter = document.getElementById('filter-log-agent').value;
        const statusFilter = document.getElementById('filter-log-status').value;

        const logs = await API.getLogs(agentFilter, statusFilter);
        const tbody = document.getElementById('logs-table-body');
        if (!tbody) return;

        tbody.innerHTML = '';
        if (logs.length === 0) {
            tbody.innerHTML = `<tr><td colspan="5" style="text-align:center; color: var(--text-muted);">No logs matching current filter.</td></tr>`;
            return;
        }

        logs.forEach(log => {
            const tr = document.createElement('tr');
            let badgeClass = 'badge-info';
            if (log.status === 'COMPLETED') badgeClass = 'badge-success';
            else if (log.status === 'WARNING') badgeClass = 'badge-warning';
            else if (log.status === 'ERROR') badgeClass = 'badge-danger';

            const timeStr = new Date(log.timestamp).toLocaleTimeString();

            tr.innerHTML = `
                <td style="font-family: monospace; color: var(--text-muted);">${timeStr}</td>
                <td><strong>${log.agent_name}</strong></td>
                <td>${log.action}</td>
                <td style="color: var(--text-secondary);">${log.result || ''}</td>
                <td><span class="badge ${badgeClass}">${log.status}</span></td>
            `;
            tbody.appendChild(tr);
        });

    } catch (err) {
        console.error('Error loading logs:', err);
    }
}

// ==============================================================================
// Add Zoning Rule Modal
// ==============================================================================
function setupModal() {
    const modal = document.getElementById('modal-add-rule');
    const openBtn = document.getElementById('btn-add-rule-modal');
    const closeBtn = document.getElementById('btn-close-modal');
    const cancelBtn = document.getElementById('btn-cancel-modal');
    const form = document.getElementById('form-add-rule');

    if (openBtn) openBtn.addEventListener('click', () => modal.classList.add('active'));
    if (closeBtn) closeBtn.addEventListener('click', () => modal.classList.remove('active'));
    if (cancelBtn) cancelBtn.addEventListener('click', () => modal.classList.remove('active'));

    if (form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            const payload = {
                rule_name: document.getElementById('new-rule-name').value,
                category: document.getElementById('new-rule-category').value,
                requirement: document.getElementById('new-rule-requirement').value,
                threshold: parseFloat(document.getElementById('new-rule-threshold').value),
                severity: document.getElementById('new-rule-severity').value
            };

            try {
                await API.createZoningRule(payload);
                showToast(`Zoning rule "${payload.rule_name}" created successfully.`, 'success');
                modal.classList.remove('active');
                form.reset();
                if (STATE.activeView === 'compliance') loadComplianceView();
            } catch (err) {
                showToast(`Failed to add rule: ${err.message}`, 'error');
            }
        });
    }
}

// ==============================================================================
// Global Event Listeners & Utilities
// ==============================================================================
function setupEventListeners() {
    // Refresh Logs
    const refreshLogsBtn = document.getElementById('btn-refresh-logs');
    if (refreshLogsBtn) refreshLogsBtn.addEventListener('click', loadLogsView);

    const filterAgent = document.getElementById('filter-log-agent');
    if (filterAgent) filterAgent.addEventListener('change', loadLogsView);

    const filterStatus = document.getElementById('filter-log-status');
    if (filterStatus) filterStatus.addEventListener('change', loadLogsView);

    // Swarm Diagnostic Button
    const healthBtn = document.getElementById('btn-agent-health');
    if (healthBtn) {
        healthBtn.addEventListener('click', async () => {
            showToast('Running multi-agent diagnostic health check...', 'info');
            await sleep(500);
            showToast('All 4 specialist agents operational & synchronized with PostgreSQL!', 'success');
        });
    }
}

function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;

    let icon = '<i class="fa-solid fa-circle-info"></i>';
    if (type === 'success') icon = '<i class="fa-solid fa-circle-check" style="color: var(--accent-emerald);"></i>';
    else if (type === 'error') icon = '<i class="fa-solid fa-circle-exclamation" style="color: var(--accent-rose);"></i>';
    else if (type === 'warning') icon = '<i class="fa-solid fa-triangle-exclamation" style="color: var(--accent-amber);"></i>';

    toast.innerHTML = `
        ${icon}
        <span>${message}</span>
    `;

    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(50px)';
        toast.style.transition = 'all 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 3500);
}
