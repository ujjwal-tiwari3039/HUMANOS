"""
Relationships subsystem for the HUMANOS simulation.
Manages directional social graphs, dynamic relationship metrics (trust, friendship, respect, fear, rivalry),
decay of unattended ties, and social network structure analysis.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Set, Any


@dataclass
class Relationship:
    """Directed relationship from source_id to target_id."""
    source_id: str
    target_id: str
    trust: float = 0.0          # [-1.0, 1.0]
    friendship: float = 0.0     # [-1.0, 1.0]
    respect: float = 0.0        # [-1.0, 1.0]
    fear: float = 0.0           # [0.0, 1.0]
    rivalry: float = 0.0        # [0.0, 1.0]
    interaction_count: int = 0
    last_interaction_day: int = 0

    def clamp(self) -> None:
        """Keep relationship metrics strictly within their valid ranges."""
        self.trust = max(-1.0, min(1.0, self.trust))
        self.friendship = max(-1.0, min(1.0, self.friendship))
        self.respect = max(-1.0, min(1.0, self.respect))
        self.fear = max(0.0, min(1.0, self.fear))
        self.rivalry = max(0.0, min(1.0, self.rivalry))

    def decay(self, current_day: int, decay_rate: float = 0.03) -> None:
        """Gradually decay relationship strength towards 0 if inactive."""
        days_inactive = current_day - self.last_interaction_day
        if days_inactive > 2:
            decay_factor = (1.0 - decay_rate) ** (days_inactive - 2)
            self.trust *= decay_factor
            self.friendship *= decay_factor
            self.respect *= decay_factor
            self.fear *= decay_factor
            self.rivalry *= decay_factor
            self.clamp()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "source_id": self.source_id,
            "target_id": self.target_id,
            "trust": round(self.trust, 3),
            "friendship": round(self.friendship, 3),
            "respect": round(self.respect, 3),
            "fear": round(self.fear, 3),
            "rivalry": round(self.rivalry, 3),
            "interaction_count": self.interaction_count,
            "last_interaction_day": self.last_interaction_day,
        }


class RelationshipManager:
    """
    Manages complete NxN directional relationships between all agents in the simulation.
    """

    def __init__(self):
        # Key: (source_id, target_id) -> Relationship
        self._relationships: Dict[Tuple[str, str], Relationship] = {}

    def get_relationship(self, source_id: str, target_id: str) -> Relationship:
        """Fetch or initialize a relationship between source and target."""
        if source_id == target_id:
            # Self-relationship
            return Relationship(
                source_id=source_id,
                target_id=target_id,
                trust=1.0,
                friendship=1.0,
                respect=1.0,
                fear=0.0,
                rivalry=0.0
            )

        key = (source_id, target_id)
        if key not in self._relationships:
            self._relationships[key] = Relationship(
                source_id=source_id,
                target_id=target_id,
                trust=0.0,
                friendship=0.0,
                respect=0.0,
                fear=0.0,
                rivalry=0.0,
                interaction_count=0,
                last_interaction_day=1
            )
        return self._relationships[key]

    def modify_relationship(
        self,
        source_id: str,
        target_id: str,
        trust_delta: float = 0.0,
        friendship_delta: float = 0.0,
        respect_delta: float = 0.0,
        fear_delta: float = 0.0,
        rivalry_delta: float = 0.0,
        current_day: int = 1
    ) -> Relationship:
        """Modify specific relationship values and update interaction counters."""
        if source_id == target_id:
            return self.get_relationship(source_id, target_id)

        rel = self.get_relationship(source_id, target_id)
        rel.trust += trust_delta
        rel.friendship += friendship_delta
        rel.respect += respect_delta
        rel.fear += fear_delta
        rel.rivalry += rivalry_delta
        rel.interaction_count += 1
        rel.last_interaction_day = current_day
        rel.clamp()
        return rel

    def on_help(self, helper_id: str, recipient_id: str, current_day: int) -> Tuple[Relationship, Relationship]:
        """
        Helper helped Recipient:
        - Recipient trust in Helper +0.15, friendship +0.12, respect +0.10, rivalry -0.1
        - Helper trust in Recipient +0.05, friendship +0.06
        """
        r_recip = self.modify_relationship(
            source_id=recipient_id,
            target_id=helper_id,
            trust_delta=0.15,
            friendship_delta=0.12,
            respect_delta=0.10,
            rivalry_delta=-0.10,
            current_day=current_day
        )
        r_helper = self.modify_relationship(
            source_id=helper_id,
            target_id=recipient_id,
            trust_delta=0.05,
            friendship_delta=0.06,
            current_day=current_day
        )
        return r_helper, r_recip

    def on_betrayal_or_steal(self, victim_id: str, perpetrator_id: str, current_day: int) -> Relationship:
        """
        Perpetrator stole from or betrayed Victim:
        - Victim trust in Perpetrator -0.35, friendship -0.30, fear +0.25, rivalry +0.30
        """
        return self.modify_relationship(
            source_id=victim_id,
            target_id=perpetrator_id,
            trust_delta=-0.35,
            friendship_delta=-0.30,
            fear_delta=0.25,
            rivalry_delta=0.30,
            current_day=current_day
        )

    def on_trade_success(self, agent_a: str, agent_b: str, current_day: int) -> Tuple[Relationship, Relationship]:
        """Mutually beneficial trade reinforces trust and respect."""
        ra = self.modify_relationship(agent_a, agent_b, trust_delta=0.04, respect_delta=0.03, friendship_delta=0.02, current_day=current_day)
        rb = self.modify_relationship(agent_b, agent_a, trust_delta=0.04, respect_delta=0.03, friendship_delta=0.02, current_day=current_day)
        return ra, rb

    def on_conversation(self, agent_a: str, agent_b: str, pleasant: bool, current_day: int) -> Tuple[Relationship, Relationship]:
        """Social chat enhances or strains connection."""
        if pleasant:
            ra = self.modify_relationship(agent_a, agent_b, friendship_delta=0.06, trust_delta=0.03, current_day=current_day)
            rb = self.modify_relationship(agent_b, agent_a, friendship_delta=0.06, trust_delta=0.03, current_day=current_day)
        else:
            ra = self.modify_relationship(agent_a, agent_b, friendship_delta=-0.04, rivalry_delta=0.05, current_day=current_day)
            rb = self.modify_relationship(agent_b, agent_a, friendship_delta=-0.04, rivalry_delta=0.05, current_day=current_day)
        return ra, rb

    def on_rejection(self, asker_id: str, denier_id: str, current_day: int) -> Relationship:
        """Denier refused to help Asker."""
        return self.modify_relationship(
            source_id=asker_id,
            target_id=denier_id,
            trust_delta=-0.08,
            friendship_delta=-0.06,
            rivalry_delta=0.05,
            current_day=current_day
        )

    def decay_all(self, current_day: int) -> None:
        """Perform daily decay on all inactive relationships."""
        for rel in self._relationships.values():
            rel.decay(current_day)

    def get_agent_relationships(self, agent_id: str) -> List[Dict[str, Any]]:
        """Return all outgoing relationships for an agent."""
        results = []
        for (src, tgt), rel in self._relationships.items():
            if src == agent_id and tgt != agent_id and rel.interaction_count > 0:
                results.append(rel.to_dict())
        # Sort by total relationship strength (trust + friendship)
        results.sort(key=lambda r: (r["trust"] + r["friendship"]), reverse=True)
        return results

    def get_all_edges_for_visualization(self, threshold: float = 0.15) -> List[Dict[str, Any]]:
        """
        Exports relationship graph edges formatted for visual network components.
        Only exports significant relationships (|trust| > threshold or |friendship| > threshold or rivalry > threshold).
        """
        edges = []
        for (src, tgt), rel in self._relationships.items():
            if src == tgt:
                continue
            if abs(rel.trust) >= threshold or abs(rel.friendship) >= threshold or rel.rivalry >= threshold:
                edges.append({
                    "source": src,
                    "target": tgt,
                    "trust": round(rel.trust, 3),
                    "friendship": round(rel.friendship, 3),
                    "rivalry": round(rel.rivalry, 3),
                    "fear": round(rel.fear, 3),
                    "respect": round(rel.respect, 3),
                    "weight": round(max(abs(rel.trust), abs(rel.friendship), rel.rivalry), 3),
                    "type": "friendship" if rel.friendship > 0.2 else ("rivalry" if rel.rivalry > 0.2 else ("trust" if rel.trust > 0 else "neutral"))
                })
        return edges

    def count_friendships_and_rivalries(self, threshold: float = 0.3) -> Tuple[int, int]:
        """Count total established friendships and rivalries in population."""
        friendships = 0
        rivalries = 0
        for (src, tgt), rel in self._relationships.items():
            if src < tgt:  # undirected pairing count
                reciprocal = self._relationships.get((tgt, src))
                if reciprocal:
                    avg_friendship = (rel.friendship + reciprocal.friendship) / 2.0
                    avg_rivalry = (rel.rivalry + reciprocal.rivalry) / 2.0
                    if avg_friendship >= threshold:
                        friendships += 1
                    if avg_rivalry >= threshold:
                        rivalries += 1
        return friendships, rivalries

    def detect_social_groups(self, all_agent_ids: List[str], threshold: float = 0.25) -> List[List[str]]:
        """
        Calculates connected social clusters / communities using mutual positive friendship graph.
        """
        adj: Dict[str, Set[str]] = {aid: set() for aid in all_agent_ids}
        for (src, tgt), rel in self._relationships.items():
            if src != tgt and src in adj and tgt in adj:
                recip = self._relationships.get((tgt, src))
                if recip and (rel.friendship + recip.friendship) / 2.0 >= threshold:
                    adj[src].add(tgt)
                    adj[tgt].add(src)

        visited: Set[str] = set()
        groups: List[List[str]] = []

        for aid in all_agent_ids:
            if aid not in visited:
                group = []
                queue = [aid]
                visited.add(aid)
                while queue:
                    curr = queue.pop(0)
                    group.append(curr)
                    for neighbor in adj[curr]:
                        if neighbor not in visited:
                            visited.add(neighbor)
                            queue.append(neighbor)
                if len(group) > 1:
                    groups.append(sorted(group))

        return groups
