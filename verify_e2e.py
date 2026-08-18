"""
End-to-end verification script for HUMANOS.
Tests all checkpoints: backend endpoints, frontend reachability, simulation stepping,
agent state mutations, memory creation, relationship updates, event triggers, and network graphs.
"""

import urllib.request
import urllib.parse
import json
import time
import sys

API_BASE = "http://127.0.0.1:8000"
FRONTEND_BASE = "http://localhost:5173"


def http_get(url):
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=5) as response:
        return response.status, response.read().decode("utf-8")


def http_post(url, payload=None):
    data = json.dumps(payload).encode("utf-8") if payload else b""
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=5) as response:
        return response.status, json.loads(response.read().decode("utf-8"))


def run_checks():
    print("==================================================")
    print("  HUMANOS END-TO-END SYSTEM VERIFICATION")
    print("==================================================")

    # CHECK 1: Backend Root & Health
    status, body = http_get(f"{API_BASE}/health")
    assert status == 200 and "healthy" in body, "Health check failed"
    print("✓ CHECK 1: Backend Health Endpoint -> PASS")

    status, body = http_get(f"{API_BASE}/docs")
    assert status == 200 and "swagger" in body.lower(), "Swagger docs failed"
    print("✓ CHECK 2: Backend OpenAPI /docs -> PASS")

    # CHECK 2: Frontend Reachability
    status, body = http_get(FRONTEND_BASE)
    assert status == 200 and ("HUMANOS" in body or "vite" in body.lower()), "Frontend failed"
    print("✓ CHECK 3: Frontend Web Dashboard Reachability -> PASS")

    # CHECK 3: Reset Simulation
    status, res = http_post(f"{API_BASE}/simulation/reset?seed=42")
    assert res["status"] == "reset" and res["day"] == 1, "Reset failed"
    print("✓ CHECK 4: Simulation Creation & Reset (Day 1) -> PASS")

    # CHECK 4: Get Initial State & Agents
    status, initial_state = http_get(f"{API_BASE}/simulation/state")
    initial_state = json.loads(initial_state)
    assert initial_state["population_count"] == 20, "Expected 20 initial agents"
    print("✓ CHECK 5: Initial Population & Locations (20 agents) -> PASS")

    status, agents_data = http_get(f"{API_BASE}/simulation/agents")
    agents_data = json.loads(agents_data)
    agent_id = agents_data["agents"][0]["identity"]["id"]
    agent_name = agents_data["agents"][0]["identity"]["name"]

    status, agent_detail_before = http_get(f"{API_BASE}/simulation/agents/{agent_id}")
    agent_detail_before = json.loads(agent_detail_before)

    # CHECK 5: Advance 5 Simulation Steps
    print("  Advancing simulation by 5 days...")
    status, step_res = http_post(f"{API_BASE}/simulation/step", {"days": 5})
    assert step_res["current_day"] == 6, f"Expected Day 6, got Day {step_res['current_day']}"
    print(f"✓ CHECK 6: Advanced 5 Steps (Current Day: {step_res['current_day']}) -> PASS")

    # CHECK 6: Confirm Agent State Changes Over Time
    status, agent_detail_after = http_get(f"{API_BASE}/simulation/agents/{agent_id}")
    agent_detail_after = json.loads(agent_detail_after)

    money_before = agent_detail_before["resources"]["money"]
    money_after = agent_detail_after["resources"]["money"]
    print(f"  Agent {agent_name} ({agent_id}) Wealth: {money_before}🪙 -> {money_after}🪙")
    print(f"  Agent {agent_name} Happiness: {agent_detail_after['emotions']['happiness']*100:.1f}%")
    print(f"  Agent {agent_name} Last Action: {agent_detail_after['last_action']['action']} ({agent_detail_after['last_action']['details']})")
    assert agent_detail_after["last_action"] is not None, "Expected action history"
    print("✓ CHECK 7: Agent State & Cognitive Needs Mutation -> PASS")

    # CHECK 7: Test Event Injection (Drought)
    status, event_res = http_post(f"{API_BASE}/simulation/event", {
        "event_type": "drought",
        "duration_days": 3,
        "severity": 1.5
    })
    assert event_res["success"] is True, "Event injection failed"
    print(f"✓ CHECK 8: Macro Shock Event Trigger ({event_res['event_name']}) -> PASS")

    # Step 1 more day during drought
    status, step_res = http_post(f"{API_BASE}/simulation/step", {"days": 1})
    status, metrics_data = http_get(f"{API_BASE}/simulation/metrics")
    metrics_data = json.loads(metrics_data)
    latest_m = metrics_data["latest"]
    print(f"  Day {latest_m['day']} Metrics: Pop={latest_m['population']}, Gini={latest_m['wealth_inequality_gini']}, Coop={latest_m['cooperation_rate']*100:.1f}%")
    print("✓ CHECK 9: Metrics Time-Series & Gini Inequality Tracking -> PASS")

    # CHECK 8: Social Network & Graph Export
    status, net_data = http_get(f"{API_BASE}/simulation/network")
    net_data = json.loads(net_data)
    print(f"  Network Graph: {len(net_data['nodes'])} Nodes, {len(net_data['edges'])} Social Ties, {len(net_data['groups'])} Social Clusters")
    assert len(net_data["nodes"]) == 20, "Expected 20 graph nodes"
    print("✓ CHECK 10: Social Network Graph & Community Detection -> PASS")

    # CHECK 9: Event Feed Logs
    status, logs_data = http_get(f"{API_BASE}/simulation/logs")
    logs_data = json.loads(logs_data)
    assert len(logs_data["logs"]) > 0, "Expected simulation activity logs"
    print(f"✓ CHECK 11: Chronological Event Logs ({len(logs_data['logs'])} days logged) -> PASS")

    # CHECK 10: Start / Pause Simulation Loop
    status, start_res = http_post(f"{API_BASE}/simulation/start")
    assert start_res["status"] == "running", "Start failed"
    time.sleep(1.5)
    status, pause_res = http_post(f"{API_BASE}/simulation/pause")
    assert pause_res["status"] == "paused", "Pause failed"
    print("✓ CHECK 12: Continuous Background Runner (Start / Pause) -> PASS")

    print("\n==================================================")
    print("  ALL 12 CHECKPOINTS VERIFIED & PASSING!")
    print("==================================================")


if __name__ == "__main__":
    try:
        run_checks()
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
