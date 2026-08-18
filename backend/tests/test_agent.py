"""
Unit tests for Agent subsystem.
"""

import pytest
from app.simulation.agent import Agent, AgentIdentity, Personality, AgentResources, AgentNeeds
from app.simulation.emotions import EmotionState


def test_agent_initialization():
    identity = AgentIdentity(id="agent_01", name="Test Agent", age=30, gender="Non-binary", occupation="Farmer")
    personality = Personality(openness=0.6, conscientiousness=0.8, extraversion=0.5, agreeableness=0.7, neuroticism=0.3, risk_tolerance=0.4)
    agent = Agent(identity=identity, personality=personality)

    assert agent.identity.name == "Test Agent"
    assert agent.is_alive is True
    assert agent.needs.hunger == 0.2
    assert agent.needs.health == 1.0
    assert agent.resources.money == 10.0


def test_agent_needs_metabolism():
    agent = Agent(
        identity=AgentIdentity(id="a1", name="A1", age=25, gender="F", occupation="Laborer"),
        personality=Personality(),
        needs=AgentNeeds(hunger=0.2, thirst=0.2, energy=0.9, health=1.0)
    )

    agent.needs.metabolize()
    assert agent.needs.hunger > 0.2
    assert agent.needs.thirst > 0.2
    assert agent.needs.energy < 0.9


def test_agent_emotions_update_from_needs():
    emotions = EmotionState(happiness=0.7, stress=0.1)
    emotions.update_from_needs(hunger=0.9, thirst=0.9, energy=0.1, neuroticism=0.8)

    assert emotions.stress > 0.1
    assert emotions.happiness < 0.7


def test_agent_goals_prioritization():
    agent = Agent(
        identity=AgentIdentity(id="a1", name="A1", age=25, gender="F", occupation="Scholar"),
        personality=Personality(openness=0.9),
        needs=AgentNeeds(hunger=0.85, thirst=0.85, ambition=0.8)
    )
    agent.goals.update_priorities(agent.needs, agent.personality, agent.resources)

    # Severe hunger/thirst must elevate survival goal
    assert agent.goals.survival > 0.7
