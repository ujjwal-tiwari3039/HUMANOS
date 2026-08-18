"""
Metrics and Analytics subsystem for the HUMANOS simulation.
Tracks population dynamics, Gini wealth inequality, social cohesion, and time-series metrics.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
import numpy as np


@dataclass
class DailyMetrics:
    day: int
    population: int
    average_happiness: float
    average_stress: float
    average_trust: float
    average_hunger: float
    average_thirst: float
    average_energy: float
    cooperation_rate: float
    conflict_rate: float
    wealth_inequality_gini: float
    food_availability: float
    water_availability: float
    number_of_friendships: int
    number_of_rivalries: int
    number_of_social_groups: int
    daily_trade_volume: float
    deaths: int = 0
    births: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "day": self.day,
            "population": self.population,
            "average_happiness": round(self.average_happiness, 3),
            "average_stress": round(self.average_stress, 3),
            "average_trust": round(self.average_trust, 3),
            "average_hunger": round(self.average_hunger, 3),
            "average_thirst": round(self.average_thirst, 3),
            "average_energy": round(self.average_energy, 3),
            "cooperation_rate": round(self.cooperation_rate, 3),
            "conflict_rate": round(self.conflict_rate, 3),
            "wealth_inequality_gini": round(self.wealth_inequality_gini, 3),
            "food_availability": round(self.food_availability, 1),
            "water_availability": round(self.water_availability, 1),
            "number_of_friendships": self.number_of_friendships,
            "number_of_rivalries": self.number_of_rivalries,
            "number_of_social_groups": self.number_of_social_groups,
            "daily_trade_volume": round(self.daily_trade_volume, 2),
            "deaths": self.deaths,
            "births": self.births,
        }


def calculate_gini_coefficient(wealth_values: List[float]) -> float:
    """
    Computes standard economic Gini coefficient of wealth inequality.
    G = 0 represents perfect equality, G = 1 represents maximal inequality.
    """
    if not wealth_values or len(wealth_values) < 2:
        return 0.0

    arr = np.array(wealth_values, dtype=np.float64)
    if np.all(arr <= 0.0):
        return 0.0

    # Shift minimum if negatives exist
    if np.min(arr) < 0:
        arr -= np.min(arr)

    arr = np.sort(arr)
    n = len(arr)
    index = np.arange(1, n + 1)
    total = np.sum(arr)
    if total == 0:
        return 0.0

    gini = (2.0 * np.sum(index * arr)) / (n * total) - (n + 1.0) / n
    return float(np.clip(gini, 0.0, 1.0))


class MetricsTracker:
    """
    Collects, aggregates, and stores historical simulation metrics.
    """

    def __init__(self):
        self.history: List[DailyMetrics] = []
        self.cumulative_deaths: int = 0
        self.cumulative_births: int = 0

    def compute_daily_metrics(self, world: Any, daily_action_results: List[Any]) -> DailyMetrics:
        """Calculates comprehensive day-end statistical indicators."""
        alive_agents = [a for a in world.agents if a.is_alive]
        pop_count = len(alive_agents)

        if pop_count == 0:
            avg_happ = avg_stress = avg_trust = avg_hunger = avg_thirst = avg_energy = 0.0
            gini = 0.0
        else:
            avg_happ = float(np.mean([a.emotions.happiness for a in alive_agents]))
            avg_stress = float(np.mean([a.emotions.stress for a in alive_agents]))
            avg_hunger = float(np.mean([a.needs.hunger for a in alive_agents]))
            avg_thirst = float(np.mean([a.needs.thirst for a in alive_agents]))
            avg_energy = float(np.mean([a.needs.energy for a in alive_agents]))

            # Wealth valuation = Money + (Food * Price) + (Water * Price)
            food_p = world.economy.current_food_price
            water_p = world.economy.current_water_price
            wealth_list = [
                a.resources.money + a.resources.food * food_p + a.resources.water * water_p
                for a in alive_agents
            ]
            gini = calculate_gini_coefficient(wealth_list)

        # Average trust in society
        trust_vals = []
        for (src, tgt), rel in world.relationships._relationships.items():
            if src != tgt and rel.interaction_count > 0:
                trust_vals.append(rel.trust)
        avg_trust = float(np.mean(trust_vals)) if trust_vals else 0.0

        # Action Classification (Cooperation vs Conflict)
        total_actions = len(daily_action_results)
        coop_actions = sum(
            1 for r in daily_action_results
            if r.action_type.value in ("give_food", "help_agent", "share_resources", "form_friendship", "buy_food", "sell_food")
            and r.success
        )
        conflict_actions = sum(
            1 for r in daily_action_results
            if r.action_type.value == "steal" or (r.action_type.value == "talk" and not r.success)
        )

        cooperation_rate = (coop_actions / max(1, total_actions))
        conflict_rate = (conflict_actions / max(1, total_actions))

        # Resources
        total_food = (
            sum(a.resources.food for a in alive_agents) +
            world.locations["farm"].available_food +
            world.economy.market_food_stock
        )
        total_water = (
            sum(a.resources.water for a in alive_agents) +
            world.locations["water_source"].available_water +
            world.economy.market_water_stock
        )

        # Network metrics
        friendships, rivalries = world.relationships.count_friendships_and_rivalries()
        social_groups = world.relationships.detect_social_groups([a.identity.id for a in alive_agents])

        daily_metric = DailyMetrics(
            day=world.day,
            population=pop_count,
            average_happiness=avg_happ,
            average_stress=avg_stress,
            average_trust=avg_trust,
            average_hunger=avg_hunger,
            average_thirst=avg_thirst,
            average_energy=avg_energy,
            cooperation_rate=cooperation_rate,
            conflict_rate=conflict_rate,
            wealth_inequality_gini=gini,
            food_availability=total_food,
            water_availability=total_water,
            number_of_friendships=friendships,
            number_of_rivalries=rivalries,
            number_of_social_groups=len(social_groups),
            daily_trade_volume=world.economy.total_trade_volume_daily,
            deaths=self.cumulative_deaths,
            births=self.cumulative_births
        )

        self.history.append(daily_metric)
        return daily_metric

    def get_latest(self) -> Optional[Dict[str, Any]]:
        return self.history[-1].to_dict() if self.history else None

    def get_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        return [m.to_dict() for m in self.history[-limit:]]
