"""
Integration tests for FastAPI endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root_endpoint():
    res = client.get("/")
    assert res.status_code == 200
    assert res.json()["project"] == "HUMANOS"


def test_get_simulation_state():
    res = client.get("/simulation/state")
    assert res.status_code == 200
    data = res.json()
    assert "day" in data
    assert "economy" in data
    assert "locations" in data


def test_simulation_step_and_metrics():
    res = client.post("/simulation/step", json={"days": 2})
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "stepped"
    assert data["steps_executed"] == 2

    # Check metrics endpoint
    metrics_res = client.get("/simulation/metrics")
    assert metrics_res.status_code == 200
    metrics_data = metrics_res.json()
    assert len(metrics_data["history"]) >= 2


def test_get_agents_and_agent_detail():
    res = client.get("/simulation/agents")
    assert res.status_code == 200
    agents = res.json()["agents"]
    assert len(agents) == 20

    agent_id = agents[0]["identity"]["id"]
    detail_res = client.get(f"/simulation/agents/{agent_id}")
    assert detail_res.status_code == 200
    detail_data = detail_res.json()
    assert "personality" in detail_data
    assert "needs" in detail_data
    assert "relationships" in detail_data


def test_trigger_event_api():
    res = client.post("/simulation/event", json={
        "event_type": "food_shortage",
        "duration_days": 3,
        "severity": 1.5
    })
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert data["event_type"] == "food_shortage"


def test_get_network_graph():
    res = client.get("/simulation/network")
    assert res.status_code == 200
    data = res.json()
    assert "nodes" in data
    assert "edges" in data
    assert len(data["nodes"]) == 20


def test_reset_simulation_api():
    res = client.post("/simulation/reset?seed=100")
    assert res.status_code == 200
    data = res.json()
    assert data["day"] == 1
    assert data["status"] == "reset"
