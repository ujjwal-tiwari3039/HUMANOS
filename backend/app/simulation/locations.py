"""
Locations subsystem for the HUMANOS simulation.
Defines village spatial locations, capacities, coordinates, and local resource nodes.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Set, Any


class LocationType(str, Enum):
    HOME = "home"
    MARKET = "market"
    FARM = "farm"
    WATER_SOURCE = "water_source"
    COMMUNITY_AREA = "community_area"


@dataclass
class VillageLocation:
    """A distinct location in the simulated village."""
    id: str
    name: str
    type: LocationType
    description: str
    x: float  # Map X coordinate (0 - 100)
    y: float  # Map Y coordinate (0 - 100)
    capacity: int = 50
    current_occupants: Set[str] = field(default_factory=set)
    available_food: float = 0.0
    available_water: float = 0.0
    max_food_capacity: float = 1000.0
    max_water_capacity: float = 1000.0

    def add_occupant(self, agent_id: str) -> bool:
        if len(self.current_occupants) < self.capacity:
            self.current_occupants.add(agent_id)
            return True
        return False

    def remove_occupant(self, agent_id: str) -> None:
        self.current_occupants.discard(agent_id)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "type": self.type.value,
            "description": self.description,
            "coordinates": {"x": self.x, "y": self.y},
            "occupant_count": len(self.current_occupants),
            "occupants": list(self.current_occupants),
            "available_food": round(self.available_food, 1),
            "available_water": round(self.available_water, 1),
        }


def create_default_village_locations() -> Dict[str, VillageLocation]:
    """Generates the standard layout of the village."""
    return {
        "market": VillageLocation(
            id="market",
            name="Village Market & Bazaars",
            type=LocationType.MARKET,
            description="The bustling commercial center where merchants trade food, water, and goods.",
            x=50.0,
            y=50.0,
            capacity=30,
            available_food=120.0,
            available_water=150.0
        ),
        "farm": VillageLocation(
            id="farm",
            name="Community Agrarian Fields",
            type=LocationType.FARM,
            description="Lush farming plots where crops and grains are cultivated.",
            x=20.0,
            y=25.0,
            capacity=25,
            available_food=300.0,
            available_water=40.0
        ),
        "water_source": VillageLocation(
            id="water_source",
            name="Crystal Spring & Well",
            type=LocationType.WATER_SOURCE,
            description="Natural freshwater spring providing clean water for the entire settlement.",
            x=80.0,
            y=25.0,
            capacity=25,
            available_food=10.0,
            available_water=450.0
        ),
        "community_area": VillageLocation(
            id="community_area",
            name="Town Square & Amphitheater",
            type=LocationType.COMMUNITY_AREA,
            description="The central gathering area for discussions, festivals, and forming relationships.",
            x=50.0,
            y=78.0,
            capacity=40,
            available_food=20.0,
            available_water=30.0
        ),
        "homes": VillageLocation(
            id="homes",
            name="Residential Quarters",
            type=LocationType.HOME,
            description="Neighborhood of houses and dwellings where agents rest and store possessions.",
            x=50.0,
            y=20.0,
            capacity=40,
            available_food=40.0,
            available_water=40.0
        )
    }
