"""
Unit tests for Needs and Resource consumption.
"""

import pytest
from app.simulation.needs import AgentNeeds


def test_satisfy_hunger():
    needs = AgentNeeds(hunger=0.8, stress=0.5, happiness=0.3)
    satisfied = needs.satisfy_hunger(0.4)

    assert pytest.approx(satisfied, 0.01) == 0.4
    assert pytest.approx(needs.hunger, 0.01) == 0.4
    assert needs.happiness > 0.3
    assert needs.stress < 0.5


def test_satisfy_thirst():
    needs = AgentNeeds(thirst=0.9, stress=0.6)
    satisfied = needs.satisfy_thirst(0.5)

    assert pytest.approx(satisfied, 0.01) == 0.5
    assert pytest.approx(needs.thirst, 0.01) == 0.4
    assert needs.stress < 0.6


def test_sleep_energy_restoration():
    needs = AgentNeeds(energy=0.2, stress=0.7)
    gain = needs.sleep(8.0)

    assert gain > 0.5
    assert needs.energy > 0.7
    assert needs.stress < 0.7


def test_health_damage_from_severe_starvation():
    needs = AgentNeeds(hunger=0.95, thirst=0.95, health=1.0)
    needs.metabolize()

    assert needs.health < 1.0
    assert needs.stress > 0.1
