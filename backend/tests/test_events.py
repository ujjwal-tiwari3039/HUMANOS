"""
Unit tests for Event Engine subsystem.
"""

import pytest
from app.simulation.world import World
from app.simulation.events import EventType


def test_food_shortage_event_impact():
    world = World(seed=42)
    initial_farm_food = world.locations["farm"].available_food

    ev = world.events.trigger_event(EventType.FOOD_SHORTAGE, world, duration_days=3, severity=1.0)
    assert len(world.events.active_events) == 1
    assert world.locations["farm"].available_food < initial_farm_food


def test_drought_event_impact():
    world = World(seed=42)
    initial_water = world.locations["water_source"].available_water

    ev = world.events.trigger_event(EventType.DROUGHT, world, duration_days=3, severity=1.0)
    assert world.locations["water_source"].available_water < initial_water


def test_event_lifecycle_and_expiration():
    world = World(seed=42)
    world.events.trigger_event(EventType.ECONOMIC_BOOM, world, duration_days=2, severity=1.0)
    assert world.economy.economic_multiplier > 1.0

    # Step 1
    world.events.step(world)
    assert len(world.events.active_events) == 1

    # Step 2 (expires)
    world.events.step(world)
    assert len(world.events.active_events) == 0
    assert world.economy.economic_multiplier == 1.0
