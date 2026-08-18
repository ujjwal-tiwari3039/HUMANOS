"""
Memory subsystem for the HUMANOS simulation.
Provides episodic memory storage, decay, and relevance-based associative retrieval.
Uses SQLite for persistent storage with in-memory indexing for high-performance simulation ticks.
"""

import sqlite3
import math
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any


@dataclass
class MemoryItem:
    """A single episodic memory record."""
    id: Optional[int] = None
    agent_id: str = ""
    day: int = 1
    tick: int = 0
    event_type: str = "general"
    actor_id: str = ""
    target_id: Optional[str] = None
    description: str = ""
    importance: float = 0.5        # [0.0, 1.0]
    emotional_value: float = 0.0   # [-1.0, 1.0]
    trust_delta: float = 0.0
    friendship_delta: float = 0.0
    rivalry_delta: float = 0.0
    created_at: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "agent_id": self.agent_id,
            "day": self.day,
            "tick": self.tick,
            "event_type": self.event_type,
            "actor_id": self.actor_id,
            "target_id": self.target_id,
            "description": self.description,
            "importance": round(self.importance, 3),
            "emotional_value": round(self.emotional_value, 3),
            "relationship_effect": {
                "trust": round(self.trust_delta, 3),
                "friendship": round(self.friendship_delta, 3),
                "rivalry": round(self.rivalry_delta, 3),
            }
        }


class MemorySystem:
    """
    Manages episodic memory for one or more agents.
    Backs memory with SQLite while maintaining an in-memory buffer for fast lookup.
    """

    def __init__(self, db_path: str = ":memory:"):
        self.db_path = db_path
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_db()

    def _init_db(self) -> None:
        """Initialize memory schema and indexes."""
        cursor = self._conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id TEXT NOT NULL,
                day INTEGER NOT NULL,
                tick INTEGER NOT NULL,
                event_type TEXT NOT NULL,
                actor_id TEXT NOT NULL,
                target_id TEXT,
                description TEXT NOT NULL,
                importance REAL NOT NULL,
                emotional_value REAL NOT NULL,
                trust_delta REAL DEFAULT 0.0,
                friendship_delta REAL DEFAULT 0.0,
                rivalry_delta REAL DEFAULT 0.0
            );
        """)
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_mem_agent ON memories(agent_id);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_mem_target ON memories(agent_id, target_id);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_mem_type ON memories(agent_id, event_type);")
        self._conn.commit()

    def add_memory(
        self,
        agent_id: str,
        day: int,
        tick: int,
        event_type: str,
        actor_id: str,
        description: str,
        importance: float = 0.5,
        emotional_value: float = 0.0,
        target_id: Optional[str] = None,
        trust_delta: float = 0.0,
        friendship_delta: float = 0.0,
        rivalry_delta: float = 0.0,
    ) -> MemoryItem:
        """Store an episodic memory."""
        # Clamp bounds
        importance = max(0.0, min(1.0, importance))
        emotional_value = max(-1.0, min(1.0, emotional_value))

        cursor = self._conn.cursor()
        cursor.execute("""
            INSERT INTO memories (
                agent_id, day, tick, event_type, actor_id, target_id,
                description, importance, emotional_value,
                trust_delta, friendship_delta, rivalry_delta
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            agent_id, day, tick, event_type, actor_id, target_id,
            description, importance, emotional_value,
            trust_delta, friendship_delta, rivalry_delta
        ))
        self._conn.commit()
        mem_id = cursor.lastrowid

        return MemoryItem(
            id=mem_id,
            agent_id=agent_id,
            day=day,
            tick=tick,
            event_type=event_type,
            actor_id=actor_id,
            target_id=target_id,
            description=description,
            importance=importance,
            emotional_value=emotional_value,
            trust_delta=trust_delta,
            friendship_delta=friendship_delta,
            rivalry_delta=rivalry_delta
        )

    def retrieve_relevant(
        self,
        agent_id: str,
        current_day: int,
        target_id: Optional[str] = None,
        event_type: Optional[str] = None,
        top_k: int = 5,
        decay_factor: float = 0.92
    ) -> List[MemoryItem]:
        """
        Retrieve memories scored by:
        Score = Importance * (decay_factor ^ (current_day - memory_day)) * TargetMatchMultiplier * EventTypeMultiplier
        """
        cursor = self._conn.cursor()
        query = "SELECT * FROM memories WHERE agent_id = ?"
        params = [agent_id]

        cursor.execute(query, params)
        rows = cursor.fetchall()
        if not rows:
            return []

        scored_memories = []
        for r in rows:
            day_diff = max(0, current_day - r["day"])
            recency = math.pow(decay_factor, day_diff)
            
            # Target agent relevance multiplier
            target_multiplier = 1.0
            if target_id is not None:
                if r["target_id"] == target_id or r["actor_id"] == target_id:
                    target_multiplier = 2.5
                else:
                    target_multiplier = 0.5

            # Event type multiplier
            event_multiplier = 1.5 if (event_type and r["event_type"] == event_type) else 1.0

            # Emotional salience bonus
            salience = 1.0 + abs(r["emotional_value"]) * 0.5

            score = r["importance"] * recency * target_multiplier * event_multiplier * salience

            item = MemoryItem(
                id=r["id"],
                agent_id=r["agent_id"],
                day=r["day"],
                tick=r["tick"],
                event_type=r["event_type"],
                actor_id=r["actor_id"],
                target_id=r["target_id"],
                description=r["description"],
                importance=r["importance"],
                emotional_value=r["emotional_value"],
                trust_delta=r["trust_delta"],
                friendship_delta=r["friendship_delta"],
                rivalry_delta=r["rivalry_delta"]
            )
            scored_memories.append((score, item))

        # Sort descending by calculated relevance score
        scored_memories.sort(key=lambda x: x[0], reverse=True)
        return [m[1] for m in scored_memories[:top_k]]

    def get_opinion_summary(self, agent_id: str, target_id: str, current_day: int) -> Dict[str, float]:
        """
        Computes aggregate sentiment, total interactions, and net experienced outcome with a target.
        Used by the Decision Engine to influence interpersonal choices.
        """
        cursor = self._conn.cursor()
        cursor.execute("""
            SELECT day, emotional_value, trust_delta, rivalry_delta, importance
            FROM memories
            WHERE agent_id = ? AND (target_id = ? OR actor_id = ?)
        """, (agent_id, target_id, target_id))
        rows = cursor.fetchall()

        if not rows:
            return {
                "interaction_count": 0,
                "net_sentiment": 0.0,
                "trust_impact": 0.0,
                "rivalry_impact": 0.0,
                "rejection_history": 0,
            }

        net_sentiment = 0.0
        trust_impact = 0.0
        rivalry_impact = 0.0
        rejection_count = 0

        for r in rows:
            decay = math.pow(0.9, max(0, current_day - r["day"]))
            net_sentiment += r["emotional_value"] * r["importance"] * decay
            trust_impact += r["trust_delta"] * decay
            rivalry_impact += r["rivalry_delta"] * decay
            if r["emotional_value"] < -0.4:
                rejection_count += 1

        return {
            "interaction_count": len(rows),
            "net_sentiment": round(net_sentiment, 3),
            "trust_impact": round(trust_impact, 3),
            "rivalry_impact": round(rivalry_impact, 3),
            "rejection_history": rejection_count,
        }

    def get_recent_agent_memories(self, agent_id: str, limit: int = 10) -> List[MemoryItem]:
        """Fetch the most recent memories of an agent."""
        cursor = self._conn.cursor()
        cursor.execute("""
            SELECT * FROM memories
            WHERE agent_id = ?
            ORDER BY day DESC, tick DESC, id DESC
            LIMIT ?
        """, (agent_id, limit))
        rows = cursor.fetchall()
        return [
            MemoryItem(
                id=r["id"],
                agent_id=r["agent_id"],
                day=r["day"],
                tick=r["tick"],
                event_type=r["event_type"],
                actor_id=r["actor_id"],
                target_id=r["target_id"],
                description=r["description"],
                importance=r["importance"],
                emotional_value=r["emotional_value"],
                trust_delta=r["trust_delta"],
                friendship_delta=r["friendship_delta"],
                rivalry_delta=r["rivalry_delta"]
            )
            for r in rows
        ]

    def clear(self) -> None:
        """Wipe database for simulation reset."""
        cursor = self._conn.cursor()
        cursor.execute("DELETE FROM memories")
        self._conn.commit()

    def close(self) -> None:
        """Close SQLite connection."""
        self._conn.close()
