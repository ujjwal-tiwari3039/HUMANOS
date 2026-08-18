"""
World simulation core for HUMANOS.
Coordinates the multi-agent population, spatial village locations, market economy,
event engine, relationship networks, and deterministic simulation execution.
"""

from typing import Dict, List, Optional, Any, Tuple
import random
import numpy as np

from .agent import Agent, AgentIdentity, Personality, AgentResources, AgentNeeds, Goals, AgentBeliefs
from .emotions import EmotionState
from .locations import VillageLocation, LocationType, create_default_village_locations
from .economy import MarketEconomy, JOBS
from .events import EventEngine, EventType
from .relationships import RelationshipManager
from .memory import MemorySystem
from .metrics import MetricsTracker
from .actions import ActionResult, ActionType


DEFAULT_AGENT_PROFILES = [
    {"name": "Aiden Cole", "age": 28, "gender": "Male", "occupation": "Farmer", "openness": 0.45, "conscientiousness": 0.85, "extraversion": 0.40, "agreeableness": 0.70, "neuroticism": 0.25, "risk_tolerance": 0.30},
    {"name": "Elena Rostova", "age": 34, "gender": "Female", "occupation": "Merchant", "openness": 0.80, "conscientiousness": 0.75, "extraversion": 0.85, "agreeableness": 0.40, "neuroticism": 0.35, "risk_tolerance": 0.75},
    {"name": "Kiran Patel", "age": 42, "gender": "Male", "occupation": "Scholar", "openness": 0.90, "conscientiousness": 0.80, "extraversion": 0.35, "agreeableness": 0.75, "neuroticism": 0.20, "risk_tolerance": 0.25},
    {"name": "Maya Lin", "age": 25, "gender": "Female", "occupation": "Healer", "openness": 0.65, "conscientiousness": 0.80, "extraversion": 0.70, "agreeableness": 0.95, "neuroticism": 0.30, "risk_tolerance": 0.20},
    {"name": "Marcus Vance", "age": 39, "gender": "Male", "occupation": "Artisan", "openness": 0.75, "conscientiousness": 0.60, "extraversion": 0.50, "agreeableness": 0.50, "neuroticism": 0.45, "risk_tolerance": 0.60},
    {"name": "Sara Jenkins", "age": 31, "gender": "Female", "occupation": "WaterGatherer", "openness": 0.35, "conscientiousness": 0.70, "extraversion": 0.60, "agreeableness": 0.80, "neuroticism": 0.25, "risk_tolerance": 0.35},
    {"name": "Lucas Silva", "age": 22, "gender": "Male", "occupation": "Laborer", "openness": 0.55, "conscientiousness": 0.45, "extraversion": 0.75, "agreeableness": 0.45, "neuroticism": 0.55, "risk_tolerance": 0.70},
    {"name": "Chloe Dupont", "age": 29, "gender": "Female", "occupation": "Farmer", "openness": 0.40, "conscientiousness": 0.90, "extraversion": 0.30, "agreeableness": 0.65, "neuroticism": 0.20, "risk_tolerance": 0.25},
    {"name": "Tariq Mansour", "age": 47, "gender": "Male", "occupation": "Merchant", "openness": 0.70, "conscientiousness": 0.80, "extraversion": 0.80, "agreeableness": 0.55, "neuroticism": 0.20, "risk_tolerance": 0.65},
    {"name": "Nora Al-Hassan", "age": 26, "gender": "Female", "occupation": "Scholar", "openness": 0.85, "conscientiousness": 0.70, "extraversion": 0.60, "agreeableness": 0.70, "neuroticism": 0.30, "risk_tolerance": 0.40},
    {"name": "Viktor Brandt", "age": 52, "gender": "Male", "occupation": "Laborer", "openness": 0.30, "conscientiousness": 0.65, "extraversion": 0.25, "agreeableness": 0.35, "neuroticism": 0.60, "risk_tolerance": 0.50},
    {"name": "Isabella Rossi", "age": 33, "gender": "Female", "occupation": "Artisan", "openness": 0.85, "conscientiousness": 0.55, "extraversion": 0.65, "agreeableness": 0.60, "neuroticism": 0.40, "risk_tolerance": 0.55},
    {"name": "Jin Woo", "age": 36, "gender": "Male", "occupation": "Farmer", "openness": 0.40, "conscientiousness": 0.85, "extraversion": 0.45, "agreeableness": 0.75, "neuroticism": 0.15, "risk_tolerance": 0.30},
    {"name": "Amara Okafor", "age": 30, "gender": "Female", "occupation": "Healer", "openness": 0.70, "conscientiousness": 0.85, "extraversion": 0.75, "agreeableness": 0.90, "neuroticism": 0.20, "risk_tolerance": 0.20},
    {"name": "Dmitri Volkov", "age": 44, "gender": "Male", "occupation": "WaterGatherer", "openness": 0.30, "conscientiousness": 0.75, "extraversion": 0.40, "agreeableness": 0.50, "neuroticism": 0.35, "risk_tolerance": 0.40},
    {"name": "Hannah Abbott", "age": 24, "gender": "Female", "occupation": "Laborer", "openness": 0.50, "conscientiousness": 0.50, "extraversion": 0.55, "agreeableness": 0.60, "neuroticism": 0.45, "risk_tolerance": 0.45},
    {"name": "Gabriel Santos", "age": 38, "gender": "Male", "occupation": "Artisan", "openness": 0.80, "conscientiousness": 0.70, "extraversion": 0.50, "agreeableness": 0.65, "neuroticism": 0.25, "risk_tolerance": 0.40},
    {"name": "Yuki Tanaka", "age": 27, "gender": "Female", "occupation": "Farmer", "openness": 0.45, "conscientiousness": 0.90, "extraversion": 0.35, "agreeableness": 0.80, "neuroticism": 0.15, "risk_tolerance": 0.20},
    {"name": "Mateo Morales", "age": 35, "gender": "Male", "occupation": "Merchant", "openness": 0.75, "conscientiousness": 0.65, "extraversion": 0.85, "agreeableness": 0.45, "neuroticism": 0.40, "risk_tolerance": 0.80},
    {"name": "Sophia Zhang", "age": 41, "gender": "Female", "occupation": "Scholar", "openness": 0.92, "conscientiousness": 0.85, "extraversion": 0.45, "agreeableness": 0.70, "neuroticism": 0.20, "risk_tolerance": 0.30},
]


class World:
    """
    Complete World Simulation Manager for HUMANOS.
    """

    def __init__(self, seed: Optional[int] = 42, agent_count: int = 20, db_path: str = ":memory:"):
        self.seed = seed
        self.rng = random.Random(seed)
        self.day = 1
        self.tick = 0
        self.is_running = False

        # Core subsystems
        self.locations: Dict[str, VillageLocation] = create_default_village_locations()
        self.economy = MarketEconomy()
        self.events = EventEngine()
        self.relationships = RelationshipManager()
        self.memory = MemorySystem(db_path=db_path)
        self.metrics = MetricsTracker()

        # Simulation activity logs
        self.daily_logs: List[Dict[str, Any]] = []

        # Population
        self.agents: List[Agent] = []
        self._initialize_population(agent_count)

        # Baseline metrics calculation
        self.metrics.compute_daily_metrics(self, [])

    def _initialize_population(self, count: int) -> None:
        """Create initial agents with defined archetypes and randomized variability."""
        profiles = DEFAULT_AGENT_PROFILES[:count]
        for i, p in enumerate(profiles):
            agent_id = f"agent_{i+1:02d}"
            identity = AgentIdentity(
                id=agent_id,
                name=p["name"],
                age=p["age"],
                gender=p["gender"],
                occupation=p["occupation"]
            )
            personality = Personality(
                openness=p["openness"],
                conscientiousness=p["conscientiousness"],
                extraversion=p["extraversion"],
                agreeableness=p["agreeableness"],
                neuroticism=p["neuroticism"],
                risk_tolerance=p["risk_tolerance"]
            )
            # Initial resources
            init_money = round(8.0 + self.rng.random() * 12.0, 2)
            init_food = round(2.0 + self.rng.random() * 3.0, 1)
            init_water = round(2.0 + self.rng.random() * 3.0, 1)
            resources = AgentResources(money=init_money, food=init_food, water=init_water)

            agent = Agent(
                identity=identity,
                personality=personality,
                resources=resources,
                needs=AgentNeeds(
                    hunger=0.2 + self.rng.random() * 0.2,
                    thirst=0.2 + self.rng.random() * 0.2,
                    energy=0.85 + self.rng.random() * 0.15,
                    happiness=0.55 + self.rng.random() * 0.2,
                    stress=0.1 + self.rng.random() * 0.1,
                    ambition=0.4 + self.rng.random() * 0.4
                ),
                emotions=EmotionState(
                    happiness=0.55 + self.rng.random() * 0.2,
                    sadness=0.1,
                    anger=0.05,
                    fear=0.05,
                    stress=0.1,
                    gratitude=0.1
                ),
                home_location="homes"
            )
            self.agents.append(agent)
            self.locations["homes"].add_occupant(agent_id)

    def step(self) -> Dict[str, Any]:
        """
        Executes one full simulation day following the strict 12-step lifecycle:
        1. Update environment (weather & replenishment)
        2. Update active events
        3. Clear and reset daily location occupants
        4. Step agents (metabolism, perception, goal evaluation, decision, execution, memory)
        5. Process social relationships & decay
        6. Update economy & market prices
        7. Calculate metrics (Gini, cooperation, happiness)
        8. Advance day counter
        """
        daily_action_results: List[ActionResult] = []
        day_log_entries: List[str] = []

        # 1. Update environment (natural replenishment)
        self.locations["farm"].available_food = min(
            self.locations["farm"].max_food_capacity,
            self.locations["farm"].available_food + 25.0
        )
        self.locations["water_source"].available_water = min(
            self.locations["water_source"].max_water_capacity,
            self.locations["water_source"].available_water + 40.0
        )

        # 2. Update events
        self.events.step(self)

        # Reset daily economic counters
        self.economy.reset_daily_stats()

        # 3. Step each agent (shuffle order with seeded RNG for fairness)
        active_agents = [a for a in self.agents if a.is_alive]
        self.rng.shuffle(active_agents)

        for tick, agent in enumerate(active_agents):
            self.tick = tick
            res = agent.step(self, self.rng)
            daily_action_results.append(res)
            day_log_entries.append(res.details)

        # 4. Decay unattended relationships
        self.relationships.decay_all(self.day)

        # 5. Update market prices based on ending daily supply & demand
        self.economy.update_prices(len(active_agents))

        # 6. Compute metrics
        daily_metric = self.metrics.compute_daily_metrics(self, daily_action_results)

        # 7. Record daily summary log
        log_record = {
            "day": self.day,
            "events": day_log_entries,
            "active_disasters": [e.name for e in self.events.active_events],
            "metrics": daily_metric.to_dict(),
        }
        self.daily_logs.append(log_record)
        if len(self.daily_logs) > 60:
            self.daily_logs.pop(0)

        # 8. Advance day
        current_completed_day = self.day
        self.day += 1

        return {
            "day": current_completed_day,
            "metrics": daily_metric.to_dict(),
            "events_count": len(day_log_entries),
            "recent_log": day_log_entries[:10],
        }

    def reset(self, seed: Optional[int] = None) -> None:
        """Reset world back to Day 1 with clean state."""
        self.seed = seed if seed is not None else self.seed
        self.rng = random.Random(self.seed)
        self.day = 1
        self.tick = 0
        self.is_running = False

        self.locations = create_default_village_locations()
        self.economy = MarketEconomy()
        self.events = EventEngine()
        self.relationships = RelationshipManager()
        self.memory.clear()
        self.metrics = MetricsTracker()
        self.daily_logs = []
        self.agents = []

        self._initialize_population(20)
        self.metrics.compute_daily_metrics(self, [])

    def get_state(self) -> Dict[str, Any]:
        """Complete simulation state snapshot."""
        return {
            "day": self.day,
            "is_running": self.is_running,
            "seed": self.seed,
            "population_count": len([a for a in self.agents if a.is_alive]),
            "economy": self.economy.to_dict(),
            "active_events": self.events.to_dict(),
            "locations": {k: loc.to_dict() for k, loc in self.locations.items()},
            "latest_metrics": self.metrics.get_latest(),
        }

    def get_agent_by_id(self, agent_id: str) -> Optional[Agent]:
        for a in self.agents:
            if a.identity.id == agent_id:
                return a
        return None
