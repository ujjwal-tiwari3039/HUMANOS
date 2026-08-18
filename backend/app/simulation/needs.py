"""
Needs subsystem for HUMANOS simulation.
Models physiological drives (hunger, thirst, energy) and motivational state (stress, fear, ambition).
"""

from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class AgentNeeds:
    """
    Internal physiological and psychological needs of an agent.
    Values normalized [0.0, 1.0].
    Higher hunger/thirst/stress/fear represents higher urgency / deprivation.
    Higher energy/happiness/ambition represents vitality and drive.
    """
    hunger: float = 0.2
    thirst: float = 0.2
    energy: float = 0.9
    happiness: float = 0.6
    stress: float = 0.1
    fear: float = 0.05
    ambition: float = 0.5
    health: float = 1.0

    def clamp(self) -> None:
        """Keep all need values within [0.0, 1.0]."""
        self.hunger = max(0.0, min(1.0, self.hunger))
        self.thirst = max(0.0, min(1.0, self.thirst))
        self.energy = max(0.0, min(1.0, self.energy))
        self.happiness = max(0.0, min(1.0, self.happiness))
        self.stress = max(0.0, min(1.0, self.stress))
        self.fear = max(0.0, min(1.0, self.fear))
        self.ambition = max(0.0, min(1.0, self.ambition))
        self.health = max(0.0, min(1.0, self.health))

    def metabolize(self, metabolic_rate: float = 1.0) -> None:
        """
        Daily/tick biological burn:
        - Hunger increases
        - Thirst increases faster than hunger
        - Energy naturally diminishes
        - Chronic deprivation degrades health and elevates stress
        """
        self.hunger += 0.22 * metabolic_rate
        self.thirst += 0.30 * metabolic_rate
        self.energy -= 0.15 * metabolic_rate

        # Severe starvation/dehydration damages health
        if self.hunger > 0.85:
            self.health -= 0.06 * (self.hunger - 0.75)
            self.stress += 0.15
        if self.thirst > 0.85:
            self.health -= 0.08 * (self.thirst - 0.75)
            self.stress += 0.20
        if self.energy < 0.15:
            self.stress += 0.10

        # Health recovery if well-nourished and rested
        if self.hunger < 0.6 and self.thirst < 0.6 and self.energy > 0.3:
            self.health = min(1.0, self.health + 0.08)

        self.clamp()

    def satisfy_hunger(self, amount: float = 0.45) -> float:
        """Reduce hunger and return actual amount satisfied."""
        old = self.hunger
        self.hunger = max(0.0, self.hunger - amount)
        self.happiness = min(1.0, self.happiness + 0.1)
        self.stress = max(0.0, self.stress - 0.1)
        self.clamp()
        return old - self.hunger

    def satisfy_thirst(self, amount: float = 0.60) -> float:
        """Reduce thirst and return actual amount satisfied."""
        old = self.thirst
        self.thirst = max(0.0, self.thirst - amount)
        self.stress = max(0.0, self.stress - 0.08)
        self.clamp()
        return old - self.thirst

    def sleep(self, hours: float = 8.0) -> float:
        """Restore energy and reduce stress."""
        old = self.energy
        gain = min(1.0, hours * 0.12)
        self.energy = min(1.0, self.energy + gain)
        self.stress = max(0.0, self.stress - 0.25)
        self.fear = max(0.0, self.fear - 0.1)
        self.clamp()
        return self.energy - old

    def apply_exertion(self, effort: float = 0.2) -> None:
        """Expend energy due to work, travel, or physical effort."""
        self.energy = max(0.0, self.energy - effort)
        self.hunger = min(1.0, self.hunger + effort * 0.3)
        self.thirst = min(1.0, self.thirst + effort * 0.4)
        self.clamp()

    def get_urgency_score(self) -> float:
        """Overall survival urgency metric."""
        return max(self.hunger, self.thirst, (1.0 - self.energy) * 0.8)

    def is_critical(self) -> bool:
        """Returns True if agent is in severe survival danger."""
        return self.hunger > 0.85 or self.thirst > 0.85 or self.health < 0.25

    def to_dict(self) -> Dict[str, float]:
        """Serialize needs to dictionary."""
        return {
            "hunger": round(self.hunger, 3),
            "thirst": round(self.thirst, 3),
            "energy": round(self.energy, 3),
            "happiness": round(self.happiness, 3),
            "stress": round(self.stress, 3),
            "fear": round(self.fear, 3),
            "ambition": round(self.ambition, 3),
            "health": round(self.health, 3),
        }
