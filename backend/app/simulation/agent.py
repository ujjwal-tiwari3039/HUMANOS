"""
Agent subsystem for the HUMANOS simulation.
Implements the comprehensive Agent model: identity, personality, physiological needs,
state-dependent emotions, goal hierarchies, resource storage, and cognitive loop execution.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple
import random

from .needs import AgentNeeds
from .emotions import EmotionState
from .actions import ActionType, ActionExecutor, ActionResult
from .decision_engine import DecisionEngine, RuleBasedDecisionEngine


@dataclass
class AgentIdentity:
    id: str
    name: str
    age: int
    gender: str
    occupation: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "age": self.age,
            "gender": self.gender,
            "occupation": self.occupation
        }


@dataclass
class Personality:
    """Big Five Personality Traits + Risk Tolerance [0.0, 1.0]."""
    openness: float = 0.5
    conscientiousness: float = 0.5
    extraversion: float = 0.5
    agreeableness: float = 0.5
    neuroticism: float = 0.5
    risk_tolerance: float = 0.5

    def to_dict(self) -> Dict[str, float]:
        return {
            "openness": round(self.openness, 3),
            "conscientiousness": round(self.conscientiousness, 3),
            "extraversion": round(self.extraversion, 3),
            "agreeableness": round(self.agreeableness, 3),
            "neuroticism": round(self.neuroticism, 3),
            "risk_tolerance": round(self.risk_tolerance, 3),
        }


@dataclass
class Goals:
    """Dynamic goal priorities [0.0, 1.0]."""
    survival: float = 0.8
    wealth: float = 0.5
    social_connection: float = 0.5
    status: float = 0.4
    knowledge: float = 0.4
    security: float = 0.6

    def update_priorities(self, needs: AgentNeeds, personality: Personality, resources: Any) -> None:
        """Dynamic homeostatic reprioritization of goals."""
        self.survival = max(0.2, min(1.0, needs.hunger * 0.4 + needs.thirst * 0.4 + (1.0 - needs.energy) * 0.2))
        self.wealth = max(0.1, min(1.0, needs.ambition * 0.4 + (1.0 - min(1.0, resources.money / 30.0)) * 0.4 + personality.conscientiousness * 0.2))
        self.social_connection = max(0.1, min(1.0, personality.extraversion * 0.5 + personality.agreeableness * 0.3 + (1.0 - needs.happiness) * 0.2))
        self.status = max(0.1, min(1.0, needs.ambition * 0.6 + min(1.0, resources.money / 50.0) * 0.4))
        self.knowledge = max(0.1, min(1.0, personality.openness * 0.8 + (1.0 - needs.stress) * 0.2))
        self.security = max(0.1, min(1.0, needs.fear * 0.4 + needs.stress * 0.3 + (1.0 - min(1.0, (resources.food + resources.water) / 6.0)) * 0.3))

    def to_dict(self) -> Dict[str, float]:
        return {
            "survival": round(self.survival, 3),
            "wealth": round(self.wealth, 3),
            "social_connection": round(self.social_connection, 3),
            "status": round(self.status, 3),
            "knowledge": round(self.knowledge, 3),
            "security": round(self.security, 3),
        }


@dataclass
class AgentResources:
    money: float = 10.0
    food: float = 3.0
    water: float = 3.0
    possessions: List[str] = field(default_factory=lambda: ["simple_clothes", "water_flask"])

    def to_dict(self) -> Dict[str, Any]:
        return {
            "money": round(self.money, 2),
            "food": round(self.food, 2),
            "water": round(self.water, 2),
            "possessions": self.possessions,
        }


@dataclass
class AgentBeliefs:
    confidence_level: float = 0.6
    social_standing: float = 0.5
    world_optimism: float = 0.6

    def to_dict(self) -> Dict[str, float]:
        return {
            "confidence_level": round(self.confidence_level, 3),
            "social_standing": round(self.social_standing, 3),
            "world_optimism": round(self.world_optimism, 3),
        }


class Agent:
    """
    Primary autonomous human-like agent in HUMANOS.
    """

    def __init__(
        self,
        identity: AgentIdentity,
        personality: Personality,
        resources: Optional[AgentResources] = None,
        needs: Optional[AgentNeeds] = None,
        emotions: Optional[EmotionState] = None,
        decision_engine: Optional[DecisionEngine] = None,
        home_location: str = "homes"
    ):
        self.identity = identity
        self.personality = personality
        self.resources = resources or AgentResources()
        self.needs = needs or AgentNeeds()
        self.emotions = emotions or EmotionState()
        self.goals = Goals()
        self.beliefs = AgentBeliefs()
        self.current_location_id = home_location
        self.home_location_id = home_location
        self.decision_engine = decision_engine or RuleBasedDecisionEngine()
        
        self.is_alive = True
        self.last_action: Optional[Dict[str, Any]] = None
        self.recent_action_history: List[Dict[str, Any]] = []

    def perceive(self, world: Any) -> Dict[str, Any]:
        """
        Sensory perception step: observe current location occupants, prices, resources, and recent memory.
        """
        current_loc = world.locations.get(self.current_location_id)
        nearby_agents = [
            a for a in world.agents
            if a.current_location_id == self.current_location_id and a.identity.id != self.identity.id and a.is_alive
        ]
        recent_mems = world.memory.retrieve_relevant(
            agent_id=self.identity.id,
            current_day=world.day,
            top_k=3
        )
        return {
            "location": current_loc.to_dict() if current_loc else None,
            "nearby_agents": [a.identity.id for a in nearby_agents],
            "food_price": world.economy.current_food_price,
            "water_price": world.economy.current_water_price,
            "recent_memories": [m.description for m in recent_mems]
        }

    def step(self, world: Any, rng: random.Random) -> ActionResult:
        """
        Executes one full cognitive & biological tick for the agent:
        1. Needs metabolism & emotional adjustment
        2. Goal priority evaluation
        3. Perception
        4. Action decision via DecisionEngine
        5. Action execution
        6. Memory generation
        7. State updates
        """
        if not self.is_alive:
            return ActionResult(success=False, action_type=ActionType.REST, actor_id=self.identity.id, details=f"{self.identity.name} is deceased.")

        # 1. Biological metabolism
        self.needs.metabolize()

        # Automatic basic sustenance from personal inventory if hungry/thirsty
        if self.needs.hunger > 0.35 and self.resources.food >= 1.0:
            self.resources.food -= 1.0
            self.needs.satisfy_hunger(0.45)
            self.emotions.happiness = min(1.0, self.emotions.happiness + 0.08)

        if self.needs.thirst > 0.35 and self.resources.water >= 1.0:
            self.resources.water -= 1.0
            self.needs.satisfy_thirst(0.60)

        # Ambient spring drinking if at water source
        if self.needs.thirst > 0.5 and self.current_location_id == "water_source" and world.locations["water_source"].available_water >= 1.0:
            world.locations["water_source"].available_water -= 1.0
            self.needs.satisfy_thirst(0.60)

        self.emotions.update_from_needs(
            hunger=self.needs.hunger,
            thirst=self.needs.thirst,
            energy=self.needs.energy,
            neuroticism=self.personality.neuroticism
        )

        # Check mortality condition (extreme prolonged starvation or dehydration)
        if self.needs.health <= 0.05:
            self.is_alive = False
            return ActionResult(
                success=False,
                action_type=ActionType.REST,
                actor_id=self.identity.id,
                details=f"{self.identity.name} succumbed to severe physical deprivation."
            )

        # 2. Update Goals
        self.goals.update_priorities(self.needs, self.personality, self.resources)

        # 3. Decision
        action_type, target = self.decision_engine.decide(self, world, rng)

        # 4. Execution
        result = ActionExecutor.execute(action_type, self, world, target, rng)

        # 5. Create Episodic Memory
        if result.memory_created:
            world.memory.add_memory(
                agent_id=self.identity.id,
                day=world.day,
                tick=world.tick,
                event_type=result.memory_created.get("event_type", "action"),
                actor_id=self.identity.id,
                target_id=result.memory_created.get("target_id"),
                description=result.memory_created.get("description", result.details),
                importance=result.memory_created.get("importance", 0.5),
                emotional_value=result.memory_created.get("emotional_value", 0.0),
                trust_delta=result.memory_created.get("trust_delta", 0.0),
                friendship_delta=result.memory_created.get("friendship_delta", 0.0),
                rivalry_delta=result.memory_created.get("rivalry_delta", 0.0)
            )

        if result.target_memory_created and target is not None:
            world.memory.add_memory(
                agent_id=target.identity.id,
                day=world.day,
                tick=world.tick,
                event_type=result.target_memory_created.get("event_type", "action"),
                actor_id=self.identity.id,
                target_id=target.identity.id,
                description=result.target_memory_created.get("description", result.details),
                importance=result.target_memory_created.get("importance", 0.5),
                emotional_value=result.target_memory_created.get("emotional_value", 0.0),
                trust_delta=result.target_memory_created.get("trust_delta", 0.0),
                friendship_delta=result.target_memory_created.get("friendship_delta", 0.0),
                rivalry_delta=result.target_memory_created.get("rivalry_delta", 0.0)
            )

        # Record action record
        action_record = {
            "day": world.day,
            "tick": world.tick,
            "action": result.action_type.value,
            "target": target.identity.name if target else None,
            "target_id": target.identity.id if target else None,
            "success": result.success,
            "details": result.details,
            "location": self.current_location_id,
        }
        self.last_action = action_record
        self.recent_action_history.append(action_record)
        if len(self.recent_action_history) > 20:
            self.recent_action_history.pop(0)

        return result

    def to_dict(self, include_detailed_memory: bool = False, world: Optional[Any] = None) -> Dict[str, Any]:
        """Convert agent to structured JSON dictionary."""
        data = {
            "identity": self.identity.to_dict(),
            "personality": self.personality.to_dict(),
            "needs": self.needs.to_dict(),
            "emotions": self.emotions.to_dict(),
            "goals": self.goals.to_dict(),
            "resources": self.resources.to_dict(),
            "beliefs": self.beliefs.to_dict(),
            "current_location": self.current_location_id,
            "is_alive": self.is_alive,
            "last_action": self.last_action,
        }
        if include_detailed_memory and world:
            data["recent_memories"] = [
                m.to_dict() for m in world.memory.get_recent_agent_memories(self.identity.id, limit=8)
            ]
            data["relationships"] = world.relationships.get_agent_relationships(self.identity.id)

        return data
