"""
Unit tests for Metrics and Gini calculation.
"""

import pytest
from app.simulation.metrics import calculate_gini_coefficient, MetricsTracker
from app.simulation.world import World


def test_gini_perfect_equality():
    # When everyone has equal wealth, Gini is 0
    wealth = [10.0, 10.0, 10.0, 10.0, 10.0]
    gini = calculate_gini_coefficient(wealth)
    assert pytest.approx(gini, 0.001) == 0.0


def test_gini_high_inequality():
    # When 1 person has almost all wealth, Gini is close to 1
    wealth = [0.0, 0.0, 0.0, 0.0, 1000.0]
    gini = calculate_gini_coefficient(wealth)
    assert gini > 0.75


def test_daily_metrics_computation():
    world = World(seed=42)
    metrics = world.metrics.compute_daily_metrics(world, [])

    assert metrics.population == 20
    assert 0.0 <= metrics.average_happiness <= 1.0
    assert 0.0 <= metrics.wealth_inequality_gini <= 1.0
    assert metrics.food_availability > 0
