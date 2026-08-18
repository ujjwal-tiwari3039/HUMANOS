# HUMANOS: An Artificial Civilization Simulation

> **Core Research Question:**  
> *"Can human-like collective behaviour emerge from interacting artificial agents that have memory, personality, goals, emotions, relationships, resources, and environmental constraints?"*

---

## 🏛️ Executive Summary

**HUMANOS** is a multi-agent artificial civilization simulation environment designed to study emergent social structures, economic inequality, interpersonal relationships, and collective adaptation without scripted storylines or mandatory LLM dependencies.

Agents make decisions using **Multi-Attribute Utility Theory (MAUT)** grounded in:
- **Big Five Personality Traits + Risk Tolerance**
- **Homeostatic Physiological Drives (Hunger, Thirst, Energy, Health)**
- **State-Dependent Emotions (Happiness, Sadness, Anger, Fear, Stress, Gratitude)**
- **Episodic Associative Memory with Recency & Relevance Retrieval**
- **Directional Social Relationship Networks (Trust, Friendship, Respect, Fear, Rivalry)**
- **Dynamic Market Economy & Spatial Constraints**

---

## 📁 Project Architecture

```
humanos/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                  # FastAPI Application entrypoint & CORS middleware
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── routes.py            # Simulation control & query REST endpoints
│   │   │   └── schemas.py           # Pydantic v2 validation models
│   │   └── simulation/
│   │       ├── __init__.py
│   │       ├── agent.py             # Agent cognitive model, identity & lifecycle
│   │       ├── world.py             # World simulation manager & 12-step loop
│   │       ├── decision_engine.py   # DecisionEngine abstraction & RuleBasedDecisionEngine
│   │       ├── actions.py           # Action execution semantics & consequences
│   │       ├── needs.py             # Physiological metabolism & health dynamics
│   │       ├── emotions.py          # State-dependent emotion transitions & decay
│   │       ├── memory.py            # SQLite-backed episodic memory with salience
│   │       ├── relationships.py     # Directional NxN social graph & community detection
│   │       ├── economy.py           # Supply/demand price discovery & job market
│   │       ├── locations.py         # Spatial village layout & resource nodes
│   │       ├── events.py            # Macro shocks (Drought, Food Shortage, Booms)
│   │       └── metrics.py           # Gini inequality, cooperation/clash rates
│   ├── requirements.txt
│   └── tests/
│       ├── test_agent.py            # 34 comprehensive pytest unit & integration tests
│       ├── test_actions.py
│       ├── test_needs_and_resources.py
│       ├── test_relationships.py
│       ├── test_memory.py
│       ├── test_events.py
│       ├── test_determinism.py
│       ├── test_metrics.py
│       └── test_api.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Header.jsx           # Live stats, day counter & server status
│   │   │   ├── ControlPanel.jsx     # Play/Pause, Step, Reset, Event injection
│   │   │   ├── MetricsOverview.jsx  # KPI summary cards & Gini gauge
│   │   │   ├── VillageView.jsx      # 2D Spatial Village map & citizen avatars
│   │   │   ├── SocialNetworkGraph.jsx # Interactive Canvas Force Graph
│   │   │   ├── AgentInspector.jsx   # Deep-dive cognitive inspector & memory log
│   │   │   ├── EventLogger.jsx      # Chronological narrative observability feed
│   │   │   └── AnalyticsCharts.jsx  # SVG time-series charts (Happiness, Gini)
│   │   ├── App.jsx                  # Main dashboard layout & state polling
│   │   ├── api.js                   # API client interface
│   │   ├── index.css                # Glassmorphic Tailwind styles
│   │   └── main.jsx
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
├── run_simulation.py                # Standalone CLI experiment & server launcher
└── README.md
```

---

## ⚡ Quick Start & Run Commands

### 1. Backend Setup & Tests
```bash
# Navigate to backend
cd backend

# Install dependencies
pip install -r requirements.txt

# Run full test suite (34 tests)
pytest -v
```

### 2. Run Standalone Simulation Experiment (CLI Mode)
```bash
# Run a 30-day deterministic simulation with seed 42
python run_simulation.py --days 30 --seed 42
```

### 3. Run Web Dashboard (FastAPI Backend + React Frontend)

**Terminal 1: Start Backend API**
```bash
# From the project root
python run_simulation.py --server
# (Backend starts at http://127.0.0.1:8000 — Docs at http://127.0.0.1:8000/docs)
```

**Terminal 2: Start React Frontend**
```bash
cd frontend
npm install
npm run dev
# (Frontend dashboard opens at http://localhost:5173)
```

---

## 🔬 How Emergent Behavior is Generated

HUMANOS avoids scripted stories. Complex social phenomena emerge from deterministic individual optimization under resource and social constraints:

1. **Wealth Inequality (Gini Drift):**
   - Different professions have different productivity yields (Farmers generate physical food, Merchants earn margins on trade, Laborers earn baseline wages).
   - Agents with higher Conscientiousness and Ambition accumulate savings, while Open/Extroverted agents spend on leisure or exploration, generating natural Pareto wealth curves.

2. **Mutual Aid & Social Clusters:**
   - When an agent is low on food, asking a friend for help evaluates the friend's Agreeableness and mutual Trust.
   - If granted, both agents record an episodic memory with positive emotional valence ($+0.85$), boosting bilateral Trust ($+0.15$) and Friendship ($+0.12$).
   - Repeated reciprocal help cements tight social communities.

3. **Behavioral Continuity & Grudge Holding:**
   - If an agent is rejected when asking for help, they record a negative memory (valence $-0.65$, rivalry $+0.10$).
   - In subsequent days, the `RuleBasedDecisionEngine` checks historical memories: prior rejections sharply penalize the probability of approaching that agent again, preventing repetitive loops and creating genuine psychological continuity.

4. **Crime, Trust Collapses & Rivalries:**
   - Desperately starving agents or those with low Agreeableness ($< 0.25$) and high Risk Tolerance ($> 0.60$) consider stealing.
   - If caught, the victim suffers an emotional spike in Anger and Fear, reducing Trust by $-0.35$ and elevating Rivalry by $+0.30$.

---

## 📡 REST API Documentation

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/simulation/create` | Initializes world with specific `seed` and `agent_count` |
| `POST` | `/simulation/start` | Starts continuous auto-stepping simulation loop |
| `POST` | `/simulation/pause` | Pauses simulation execution |
| `POST` | `/simulation/step` | Advances simulation by $N$ days (`{"days": 1}`) |
| `POST` | `/simulation/reset` | Resets world back to Day 1 with fresh state |
| `GET` | `/simulation/state` | Returns world state, locations, economy, and active events |
| `GET` | `/simulation/agents` | Returns summary list of all 20 agents |
| `GET` | `/simulation/agents/{id}` | Returns deep agent cognitive profile, memories, and ties |
| `GET` | `/simulation/metrics` | Returns latest and time-series historical metrics |
| `GET` | `/simulation/network` | Returns nodes and weighted edges for network visualization |
| `GET` | `/simulation/logs` | Returns chronological narrative event logs |
| `POST` | `/simulation/event` | Triggers shock: `food_shortage`, `drought`, `economic_boom`, `economic_crash`, etc. |

Interactive OpenAPI documentation is live at **`http://127.0.0.1:8000/docs`**.

---

## 🚀 Phase 2 Roadmap & Planned Extensions

1. **Pluggable LLM Decision Engine (`LLMDecisionEngine`):**
   - Activate the provided `LLMDecisionEngine` interface to let local/cloud LLMs generate open-ended dialogue, trade negotiations, and legal charters.
2. **Generational Lifecycles & Heredity:**
   - Marriage, family trees, births, inheritance of accumulated wealth, and cultural trait transmission.
3. **Multi-Village Regional Economy:**
   - Multiple connected settlements with caravans, inter-village specialization, and border disputes.
4. **Governance & Institutions:**
   - Emergent voting, laws, elected leaders, taxation, and communal grain reserves.
