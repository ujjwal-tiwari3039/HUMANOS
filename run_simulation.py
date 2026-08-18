"""
HUMANOS: An Artificial Civilization Simulation
Main Runner & CLI Experimentation Script.

Usage:
    # 1. Run 30-day CLI simulation experiment:
    python run_simulation.py --days 30 --seed 42

    # 2. Start Fullstack API & Web Dashboard:
    python run_simulation.py --server
"""

import argparse
import sys
import os
import subprocess
import time

# Add backend directory to sys.path
backend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend")
sys.path.insert(0, backend_dir)

from app.simulation.world import World
from app.simulation.events import EventType


def run_cli_experiment(days: int = 20, seed: int = 42):
    print("=" * 70)
    print("  HUMANOS: An Artificial Civilization Simulation")
    print("  Research Experimentation Mode")
    print("=" * 70)
    print(f"Seed: {seed} | Population: 20 | Days to Simulate: {days}\n")

    world = World(seed=seed, agent_count=20)

    for d in range(1, days + 1):
        # Trigger an emergent environmental shock on Day 10 for testing
        if d == 10:
            print("\n[!] INJECTING EVENT: Severe Drought on Day 10")
            world.events.trigger_event(EventType.DROUGHT, world, duration_days=4, severity=1.5)

        step_res = world.step()
        m = step_res["metrics"]

        print(
            f"Day {m['day']:02d} | "
            f"Pop: {m['population']:02d} | "
            f"Happy: {m['average_happiness']*100:4.1f}% | "
            f"Stress: {m['average_stress']*100:4.1f}% | "
            f"Gini: {m['wealth_inequality_gini']:.3f} | "
            f"Coop: {m['cooperation_rate']*100:4.1f}% | "
            f"Clash: {m['conflict_rate']*100:4.1f}% | "
            f"Friends: {m['number_of_friendships']:02d} | "
            f"Rivals: {m['number_of_rivalries']:02d} | "
            f"Food: {m['food_availability']:5.1f} | "
            f"Water: {m['water_availability']:5.1f}"
        )

    print("\n" + "=" * 70)
    print("  SIMULATION EXPERIMENT COMPLETE")
    print("=" * 70)
    
    # Emergent Society Summary
    alive = [a for a in world.agents if a.is_alive]
    friendships, rivalries = world.relationships.count_friendships_and_rivalries()
    groups = world.relationships.detect_social_groups([a.identity.id for a in alive])

    print(f"\nFinal Population: {len(alive)} / 20")
    print(f"Total Mutual Friendships: {friendships}")
    print(f"Total Mutual Rivalries: {rivalries}")
    print(f"Detected Social Clusters / Communities: {len(groups)}")
    for i, g in enumerate(groups, 1):
        names = [world.get_agent_by_id(aid).identity.name for aid in g]
        print(f"  Cluster {i}: {', '.join(names)}")

    print("\nSample Recent Agent Memories:")
    for a in alive[:3]:
        mems = world.memory.get_recent_agent_memories(a.identity.id, limit=2)
        print(f"\n  [{a.identity.name} - {a.identity.occupation}]")
        for m in mems:
            print(f"    - Day {m.day} ({m.event_type}): {m.description} [val: {m.emotional_value:+.2f}]")


def run_server():
    print("=" * 70)
    print("  Starting HUMANOS FastAPI Backend Server...")
    print("=" * 70)
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True, app_dir=backend_dir)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="HUMANOS Simulation Runner")
    parser.add_argument("--days", type=int, default=20, help="Days to simulate in CLI mode")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for determinism")
    parser.add_argument("--server", action="store_true", help="Start FastAPI web backend server")

    args = parser.parse_args()

    if args.server:
        run_server()
    else:
        run_cli_experiment(days=args.days, seed=args.seed)
