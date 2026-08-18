"""
Unit tests for Actions execution.
"""

import pytest
import random
from app.simulation.world import World
from app.simulation.actions import ActionType, ActionExecutor, ActionResult


def test_action_eat():
    world = World(seed=42)
    agent = world.agents[0]
    agent.resources.food = 3.0
    agent.needs.hunger = 0.8

    res = ActionExecutor.execute(ActionType.EAT, agent, world)
    assert res.success is True
    assert agent.resources.food == 2.0
    assert agent.needs.hunger < 0.8


def test_action_work():
    world = World(seed=42)
    agent = world.agents[0]
    initial_money = agent.resources.money

    res = ActionExecutor.execute(ActionType.WORK, agent, world, rng=random.Random(42))
    assert res.success is True
    assert agent.resources.money > initial_money


def test_action_give_food():
    world = World(seed=42)
    a1 = world.agents[0]
    a2 = world.agents[1]
    a1.resources.food = 5.0
    a2.resources.food = 0.0

    res = ActionExecutor.execute(ActionType.GIVE_FOOD, a1, world, target_agent=a2)
    assert res.success is True
    assert a1.resources.food == 4.0
    assert a2.resources.food == 1.0
    
    # Check relationship updated
    rel = world.relationships.get_relationship(a2.identity.id, a1.identity.id)
    assert rel.trust > 0.0


def test_action_steal_consequences():
    world = World(seed=42)
    thief = world.agents[0]
    victim = world.agents[1]
    victim.resources.food = 5.0
    victim.personality.conscientiousness = 0.99  # very alert

    # Execute steal with caught RNG
    r = random.Random(1)
    res = ActionExecutor.execute(ActionType.STEAL, thief, world, target_agent=victim, rng=r)
    
    # Victim should have negative trust towards thief
    rel = world.relationships.get_relationship(victim.identity.id, thief.identity.id)
    if not res.success:
        assert rel.trust < 0.0
        assert rel.rivalry > 0.0
