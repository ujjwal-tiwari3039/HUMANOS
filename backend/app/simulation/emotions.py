"""
Emotions subsystem for the HUMANOS simulation.
Implements dynamic state-dependent emotions with homeostatic decay and event responsiveness.
"""

from dataclasses import dataclass, field
from typing import Dict, Any


@dataclass
class EmotionState:
    """
    Represents the internal emotional state of an agent.
    All emotions are normalized between 0.0 and 1.0.
    """
    happiness: float = 0.5
    sadness: float = 0.1
    anger: float = 0.05
    fear: float = 0.05
    stress: float = 0.1
    gratitude: float = 0.1

    # Baselines for homeostatic decay
    baseline_happiness: float = 0.5
    baseline_sadness: float = 0.1
    baseline_anger: float = 0.05
    baseline_fear: float = 0.05
    baseline_stress: float = 0.1
    baseline_gratitude: float = 0.05

    def clamp(self) -> None:
        """Ensure all emotional values remain in [0.0, 1.0]."""
        self.happiness = max(0.0, min(1.0, self.happiness))
        self.sadness = max(0.0, min(1.0, self.sadness))
        self.anger = max(0.0, min(1.0, self.anger))
        self.fear = max(0.0, min(1.0, self.fear))
        self.stress = max(0.0, min(1.0, self.stress))
        self.gratitude = max(0.0, min(1.0, self.gratitude))

    def decay_towards_baseline(self, decay_rate: float = 0.15) -> None:
        """Gradually return emotions to their baseline levels."""
        self.happiness += (self.baseline_happiness - self.happiness) * decay_rate
        self.sadness += (self.baseline_sadness - self.sadness) * decay_rate
        self.anger += (self.baseline_anger - self.anger) * decay_rate
        self.fear += (self.baseline_fear - self.fear) * decay_rate
        self.stress += (self.baseline_stress - self.stress) * decay_rate
        self.gratitude += (self.baseline_gratitude - self.gratitude) * decay_rate
        self.clamp()

    def update_from_needs(self, hunger: float, thirst: float, energy: float, neuroticism: float = 0.5) -> None:
        """
        Update emotional state based on physiological needs and neuroticism.
        High hunger/thirst increases stress and sadness. Low energy increases stress.
        """
        need_pressure = (hunger * 0.4 + thirst * 0.4 + (1.0 - energy) * 0.2)
        stress_increment = need_pressure * (0.2 + 0.2 * neuroticism)
        
        self.stress += stress_increment
        if need_pressure > 0.6:
            self.sadness += 0.15 * neuroticism
            self.happiness -= 0.2
        elif need_pressure < 0.2:
            self.happiness += 0.05
            self.stress -= 0.1
            
        self.clamp()

    def on_helped(self, benefactor_agreeableness: float = 0.5) -> None:
        """Triggered when another agent helps this agent."""
        self.gratitude = min(1.0, self.gratitude + 0.35 + 0.1 * benefactor_agreeableness)
        self.happiness = min(1.0, self.happiness + 0.25)
        self.stress = max(0.0, self.stress - 0.2)
        self.sadness = max(0.0, self.sadness - 0.15)
        self.clamp()

    def on_betrayed_or_stolen_from(self, neuroticism: float = 0.5) -> None:
        """Triggered when betrayed, stolen from, or victimized."""
        self.anger = min(1.0, self.anger + 0.4 + 0.2 * neuroticism)
        self.fear = min(1.0, self.fear + 0.3 + 0.2 * neuroticism)
        self.stress = min(1.0, self.stress + 0.35)
        self.happiness = max(0.0, self.happiness - 0.3)
        self.clamp()

    def on_successful_social(self) -> None:
        """Triggered on pleasant conversation or friend interaction."""
        self.happiness = min(1.0, self.happiness + 0.15)
        self.stress = max(0.0, self.stress - 0.1)
        self.sadness = max(0.0, self.sadness - 0.1)
        self.clamp()

    def on_rejected(self, neuroticism: float = 0.5) -> None:
        """Triggered when an ask for help or social approach is rejected."""
        self.sadness = min(1.0, self.sadness + 0.2 * (1.0 + neuroticism))
        self.happiness = max(0.0, self.happiness - 0.15)
        self.stress = min(1.0, self.stress + 0.1)
        self.clamp()

    def on_work_success(self, reward_amount: float) -> None:
        """Triggered on successful productive labor and earning."""
        self.happiness = min(1.0, self.happiness + min(0.3, reward_amount * 0.02))
        self.stress = max(0.0, self.stress - 0.05)
        self.clamp()

    def to_dict(self) -> Dict[str, float]:
        """Serialize emotions to dictionary."""
        return {
            "happiness": round(self.happiness, 3),
            "sadness": round(self.sadness, 3),
            "anger": round(self.anger, 3),
            "fear": round(self.fear, 3),
            "stress": round(self.stress, 3),
            "gratitude": round(self.gratitude, 3),
        }
