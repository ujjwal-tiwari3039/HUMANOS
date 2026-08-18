"""
Event Engine subsystem for the HUMANOS simulation.
Implements environmental shocks, macro-economic conditions, natural disasters,
and social events that dynamically affect the world and agent ecosystems.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
import random


class EventType(str, Enum):
    NORMAL_DAY = "normal_day"
    FOOD_SHORTAGE = "food_shortage"
    DROUGHT = "drought"
    ECONOMIC_BOOM = "economic_boom"
    ECONOMIC_CRASH = "economic_crash"
    DISEASE_OUTBREAK = "disease_outbreak"
    RESOURCE_DISCOVERY = "resource_discovery"
    FESTIVAL = "festival"


@dataclass
class SimulationEvent:
    event_type: EventType
    name: str
    description: str
    duration_days: int = 1
    remaining_days: int = 1
    severity: float = 1.0  # [0.5, 2.0]
    start_day: int = 1

    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": self.event_type.value,
            "name": self.name,
            "description": self.description,
            "duration_days": self.duration_days,
            "remaining_days": self.remaining_days,
            "severity": round(self.severity, 2),
            "start_day": self.start_day,
        }


class EventEngine:
    """
    Manages active global and local events, applying their continuous impacts on world resources and agents.
    """

    def __init__(self):
        self.active_events: List[SimulationEvent] = []
        self.event_log_history: List[Dict[str, Any]] = []

    def trigger_event(self, event_type: EventType, world: Any, duration_days: int = 3, severity: float = 1.0) -> SimulationEvent:
        """Manually or dynamically instantiate and activate a simulation event."""
        descriptions = {
            EventType.FOOD_SHORTAGE: "Severe crop blights and harvest failure have dramatically reduced agricultural food supplies.",
            EventType.DROUGHT: "Scorching heat waves have dried up primary springs, plunging the settlement into critical water shortage.",
            EventType.ECONOMIC_BOOM: "Trade routes have opened, bringing an influx of wealth, higher wages, and thriving commerce.",
            EventType.ECONOMIC_CRASH: "A sudden market recession has struck, slashing wages and reducing commerce.",
            EventType.DISEASE_OUTBREAK: "A seasonal epidemic has swept through the village, draining agent energy and vitality.",
            EventType.RESOURCE_DISCOVERY: "A fertile grove and freshwater aquifer were uncovered, providing abundant resources.",
            EventType.FESTIVAL: "The village unites for a communal celebration, fostering harmony, joy, and new friendships.",
            EventType.NORMAL_DAY: "Peaceful conditions prevail throughout the village with balanced resource replenishment."
        }
        names = {
            EventType.FOOD_SHORTAGE: "Crop Blight & Food Shortage",
            EventType.DROUGHT: "Severe Drought",
            EventType.ECONOMIC_BOOM: "Economic Golden Age",
            EventType.ECONOMIC_CRASH: "Economic Recession",
            EventType.DISEASE_OUTBREAK: "Seasonal Epidemic",
            EventType.RESOURCE_DISCOVERY: "Abundant Resource Discovery",
            EventType.FESTIVAL: "Village Harvest Festival",
            EventType.NORMAL_DAY: "Tranquil Day"
        }

        # Remove existing event of the same type
        self.active_events = [e for e in self.active_events if e.event_type != event_type]

        ev = SimulationEvent(
            event_type=event_type,
            name=names.get(event_type, "Unknown Event"),
            description=descriptions.get(event_type, "A notable event in the village."),
            duration_days=duration_days,
            remaining_days=duration_days,
            severity=severity,
            start_day=world.day
        )
        self.active_events.append(ev)

        # Record to history log
        self.event_log_history.append({
            "day": world.day,
            "name": ev.name,
            "type": ev.event_type.value,
            "description": ev.description,
            "severity": severity,
            "duration": duration_days
        })

        # Apply immediate onset effects
        self._apply_onset(ev, world)
        return ev

    def _apply_onset(self, event: SimulationEvent, world: Any) -> None:
        """Apply immediate shocks upon event start."""
        if event.event_type == EventType.FOOD_SHORTAGE:
            world.locations["farm"].available_food *= 0.3
            world.economy.market_food_stock *= 0.4
            world.economy.economic_multiplier = 1.4
        elif event.event_type == EventType.DROUGHT:
            world.locations["water_source"].available_water *= 0.2
            world.economy.market_water_stock *= 0.3
            world.economy.economic_multiplier = 1.3
        elif event.event_type == EventType.ECONOMIC_BOOM:
            world.economy.economic_multiplier = 1.6
            for a in world.agents:
                a.emotions.happiness = min(1.0, a.emotions.happiness + 0.15)
        elif event.event_type == EventType.ECONOMIC_CRASH:
            world.economy.economic_multiplier = 0.6
            for a in world.agents:
                a.emotions.stress = min(1.0, a.emotions.stress + 0.2)
        elif event.event_type == EventType.RESOURCE_DISCOVERY:
            world.locations["farm"].available_food += 200.0 * event.severity
            world.locations["water_source"].available_water += 300.0 * event.severity
            world.economy.market_food_stock += 80.0
            world.economy.market_water_stock += 100.0
        elif event.event_type == EventType.FESTIVAL:
            for a in world.agents:
                a.emotions.happiness = min(1.0, a.emotions.happiness + 0.3)
                a.emotions.stress = max(0.0, a.emotions.stress - 0.25)

    def step(self, world: Any) -> None:
        """Update active events daily and remove expired ones."""
        still_active = []
        for ev in self.active_events:
            ev.remaining_days -= 1
            if ev.remaining_days > 0:
                still_active.append(ev)
                # Continuous effects during event
                if ev.event_type == EventType.FOOD_SHORTAGE:
                    world.locations["farm"].available_food = max(10.0, world.locations["farm"].available_food * 0.8)
                elif ev.event_type == EventType.DROUGHT:
                    world.locations["water_source"].available_water = max(10.0, world.locations["water_source"].available_water * 0.7)
                elif ev.event_type == EventType.DISEASE_OUTBREAK:
                    for a in world.agents:
                        a.needs.apply_exertion(0.15)
                        a.emotions.fear = min(1.0, a.emotions.fear + 0.1)
            else:
                # Reset event-specific modifiers upon expiration
                if ev.event_type in (EventType.ECONOMIC_BOOM, EventType.ECONOMIC_CRASH):
                    world.economy.economic_multiplier = 1.0

        self.active_events = still_active

    def to_dict(self) -> List[Dict[str, Any]]:
        return [e.to_dict() for e in self.active_events]
