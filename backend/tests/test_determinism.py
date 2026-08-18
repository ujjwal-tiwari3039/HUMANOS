"""
Unit tests for Deterministic Simulation execution.
"""

import pytest
from app.simulation.world import World


def test_simulation_seed_determinism():
    world1 = World(seed=12345)
    world2 = World(seed=12345)

    # Step both worlds for 5 days
    for _ in range(5):
        w1_res = world1.step()
        w2_res = world2.step()

        # Day metrics must match exactly
        assert w1_res["day"] == w2_res["day"]
        assert pytest.approx(w1_res["metrics"]["average_happiness"], 0.001) == w2_res["metrics"]["average_happiness"]
        assert pytest.approx(w1_res["metrics"]["average_stress"], 0.001) == w2_res["metrics"]["average_stress"]
        assert pytest.approx(w1_res["metrics"]["wealth_inequality_gini"], 0.001) == w2_res["metrics"]["wealth_inequality_gini"]
        assert w1_res["metrics"]["number_of_friendships"] == w2_res["metrics"]["number_of_friendships"]

    # Final agent resources must be identical
    for a1, a2 in zip(world1.agents, world2.agents):
        assert pytest.approx(a1.resources.money, 0.01) == a2.resources.money
        assert pytest.approx(a1.resources.food, 0.01) == a2.resources.food
        assert pytest.approx(a1.resources.water, 0.01) == a2.resources.water
        assert pytest.approx(a1.needs.hunger, 0.01) == a2.needs.hunger
