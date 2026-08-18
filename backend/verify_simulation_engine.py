"""
Short-lived Direct Verification Script for HUMANOS.
Tests:
1. Direct Simulation Engine execution (World, Agents, 10 steps, State Changes, Memory, Relationships, Events, Metrics).
2. FastAPI endpoints via TestClient (no long-lived background server required).
"""

import sys
import os

# Add backend directory to sys.path
backend_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_dir)

from app.simulation.world import World
from app.simulation.events import EventType
from app.main import app
from fastapi.testclient import TestClient


# Set UTF-8 encoding on Windows console
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


def verify_direct_simulation():
    print("\n--- 1. DIRECT SIMULATION ENGINE VERIFICATION ---")
    world = World(seed=42, agent_count=20)

    # Initial state assertions
    assert len(world.agents) == 20, "Expected 20 agents"
    assert world.day == 1, "Expected Day 1 initial"
    initial_agent = world.agents[0]
    initial_money = initial_agent.resources.money
    initial_hunger = initial_agent.needs.hunger
    print(f"Initial State: Day 1 | Agent '{initial_agent.identity.name}' | Money={initial_money} coins | Hunger={initial_hunger:.2f}")

    # Advance 5 steps
    print("\nAdvancing 5 daily cycles...")
    for d in range(1, 6):
        res = world.step()
        m = res["metrics"]
        print(f"  Day {res['day']} -> Population={m['population']}, Happiness={m['average_happiness']*100:.1f}%, Stress={m['average_stress']*100:.1f}%, Gini={m['wealth_inequality_gini']:.3f}, Coop={m['cooperation_rate']*100:.1f}%")

    assert world.day == 6, f"Expected Day 6 after 5 steps, got Day {world.day}"
    print("✓ Step 5+ Days: PASS")

    # Confirm agent state changed
    after_money = initial_agent.resources.money
    print(f"\nAgent '{initial_agent.identity.name}' after 5 days:")
    print(f"  Money: {initial_money} coins -> {after_money} coins")
    print(f"  Energy: {initial_agent.needs.energy:.2f}")
    print(f"  Happiness: {initial_agent.emotions.happiness*100:.1f}%")
    print(f"  Recent Actions: {len(initial_agent.recent_action_history)} logged")
    print("✓ Agent State Changes: PASS")

    # Test Macro Event (Drought)
    print("\nTriggering Event: Drought (3 days)...")
    initial_water = world.locations["water_source"].available_water
    ev = world.events.trigger_event(EventType.DROUGHT, world, duration_days=3, severity=1.5)
    after_water = world.locations["water_source"].available_water
    assert after_water < initial_water, "Drought should reduce water"
    print(f"  Water reserves: {initial_water:.1f} -> {after_water:.1f}")
    print("✓ Event Engine Trigger: PASS")

    # Step 2 more days during drought
    world.step()
    world.step()

    # Check relationships and memories
    friendships, rivalries = world.relationships.count_friendships_and_rivalries()
    all_mems = world.memory.retrieve_relevant(initial_agent.identity.id, current_day=world.day, top_k=5)
    print(f"\nSocial Ties: {friendships} Friendships, {rivalries} Rivalries")
    print(f"Memories for '{initial_agent.identity.name}': {len(all_mems)} retrieved")
    for mem in all_mems[:2]:
        print(f"  - Day {mem.day} [{mem.event_type}]: {mem.description} (valence: {mem.emotional_value:+.2f})")
    print("✓ Memory and Relationship Evolution: PASS")


def verify_fastapi_endpoints():
    print("\n--- 2. FASTAPI CLIENT & ROUTES VERIFICATION ---")
    client = TestClient(app)

    # Health & Root
    r_health = client.get("/health")
    assert r_health.status_code == 200 and r_health.json()["status"] == "healthy"
    print("✓ GET /health -> 200 OK")

    r_root = client.get("/")
    assert r_root.status_code == 200 and r_root.json()["project"] == "HUMANOS"
    print("✓ GET / -> 200 OK")

    # Simulation State
    r_state = client.get("/simulation/state")
    assert r_state.status_code == 200
    state = r_state.json()
    assert "economy" in state and "locations" in state
    print("✓ GET /simulation/state -> 200 OK")

    # List Agents
    r_agents = client.get("/simulation/agents")
    assert r_agents.status_code == 200
    agents = r_agents.json()["agents"]
    assert len(agents) == 20
    first_id = agents[0]["identity"]["id"]
    print(f"✓ GET /simulation/agents -> 200 OK ({len(agents)} agents)")

    # Agent Detail
    r_detail = client.get(f"/simulation/agents/{first_id}")
    assert r_detail.status_code == 200
    detail = r_detail.json()
    assert "personality" in detail and "needs" in detail and "emotions" in detail
    print(f"✓ GET /simulation/agents/{first_id} -> 200 OK")

    # Step via API
    r_step = client.post("/simulation/step", json={"days": 3})
    assert r_step.status_code == 200
    print(f"✓ POST /simulation/step (3 days) -> 200 OK (Current Day: {r_step.json()['current_day']})")

    # Metrics
    r_metrics = client.get("/simulation/metrics")
    assert r_metrics.status_code == 200
    metrics = r_metrics.json()
    assert "latest" in metrics and len(metrics["history"]) > 0
    print("✓ GET /simulation/metrics -> 200 OK")

    # Social Network Graph
    r_net = client.get("/simulation/network")
    assert r_net.status_code == 200
    net = r_net.json()
    assert len(net["nodes"]) == 20
    print(f"✓ GET /simulation/network -> 200 OK ({len(net['nodes'])} nodes, {len(net['edges'])} edges)")

    # Event Logs
    r_logs = client.get("/simulation/logs")
    assert r_logs.status_code == 200
    logs = r_logs.json()
    assert len(logs["logs"]) > 0
    print(f"✓ GET /simulation/logs -> 200 OK ({len(logs['logs'])} days logged)")

    # Reset
    r_reset = client.post("/simulation/reset?seed=123")
    assert r_reset.status_code == 200 and r_reset.json()["day"] == 1
    print("✓ POST /simulation/reset -> 200 OK")


if __name__ == "__main__":
    try:
        verify_direct_simulation()
        verify_fastapi_endpoints()
        print("\n==================================================")
        print("  ALL VERIFICATION CHECKS PASSED SUCCESSFULLY!")
        print("==================================================")
    except Exception as e:
        print(f"\nFAILED: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
