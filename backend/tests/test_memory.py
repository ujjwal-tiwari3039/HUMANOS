"""
Unit tests for Memory subsystem.
"""

import pytest
from app.simulation.memory import MemorySystem


def test_memory_storage_and_retrieval():
    mem = MemorySystem(db_path=":memory:")
    mem.add_memory(
        agent_id="agent_01",
        day=1,
        tick=0,
        event_type="trade",
        actor_id="agent_01",
        target_id="agent_02",
        description="Traded food with Agent 02",
        importance=0.8,
        emotional_value=0.5,
        trust_delta=0.1
    )

    retrieved = mem.retrieve_relevant(agent_id="agent_01", current_day=1, target_id="agent_02")
    assert len(retrieved) == 1
    assert retrieved[0].description == "Traded food with Agent 02"
    assert retrieved[0].importance == 0.8


def test_memory_opinion_summary():
    mem = MemorySystem(db_path=":memory:")
    # Positive interaction
    mem.add_memory(
        agent_id="a1",
        day=1,
        tick=0,
        event_type="received_help",
        actor_id="a2",
        target_id="a1",
        description="A2 gave me food",
        importance=0.9,
        emotional_value=0.8,
        trust_delta=0.2
    )

    summary = mem.get_opinion_summary(agent_id="a1", target_id="a2", current_day=1)
    assert summary["interaction_count"] == 1
    assert summary["net_sentiment"] > 0.5
    assert summary["trust_impact"] > 0.15
    assert summary["rejection_history"] == 0


def test_memory_rejection_history_tracking():
    mem = MemorySystem(db_path=":memory:")
    mem.add_memory(
        agent_id="a1",
        day=1,
        tick=0,
        event_type="help_rejected",
        actor_id="a1",
        target_id="a2",
        description="A2 refused to help",
        importance=0.7,
        emotional_value=-0.7,
        trust_delta=-0.2
    )

    summary = mem.get_opinion_summary(agent_id="a1", target_id="a2", current_day=1)
    assert summary["rejection_history"] == 1
