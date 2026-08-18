"""
Unit tests for Relationships subsystem.
"""

import pytest
from app.simulation.relationships import RelationshipManager, Relationship


def test_initial_relationship():
    mgr = RelationshipManager()
    rel = mgr.get_relationship("agent_01", "agent_02")

    assert rel.trust == 0.0
    assert rel.friendship == 0.0
    assert rel.interaction_count == 0


def test_relationship_on_help():
    mgr = RelationshipManager()
    r_helper, r_recip = mgr.on_help("agent_01", "agent_02", current_day=1)

    assert r_recip.trust > 0.1
    assert r_recip.friendship > 0.1
    assert r_helper.trust > 0.0


def test_relationship_on_betrayal_or_steal():
    mgr = RelationshipManager()
    rel = mgr.on_betrayal_or_steal("victim", "thief", current_day=1)

    assert rel.trust < -0.3
    assert rel.rivalry > 0.25
    assert rel.fear > 0.2


def test_relationship_decay():
    mgr = RelationshipManager()
    mgr.modify_relationship("a1", "a2", trust_delta=0.5, friendship_delta=0.5, current_day=1)
    
    # Day 10 (inactive for 9 days)
    mgr.decay_all(current_day=10)
    rel = mgr.get_relationship("a1", "a2")

    assert rel.trust < 0.5
    assert rel.friendship < 0.5


def test_detect_social_groups():
    mgr = RelationshipManager()
    # Create cluster {a1, a2, a3}
    mgr.modify_relationship("a1", "a2", friendship_delta=0.6)
    mgr.modify_relationship("a2", "a1", friendship_delta=0.6)
    mgr.modify_relationship("a2", "a3", friendship_delta=0.6)
    mgr.modify_relationship("a3", "a2", friendship_delta=0.6)

    groups = mgr.detect_social_groups(["a1", "a2", "a3", "a4"])
    assert len(groups) >= 1
    assert "a1" in groups[0] and "a2" in groups[0] and "a3" in groups[0]
    assert "a4" not in groups[0]
