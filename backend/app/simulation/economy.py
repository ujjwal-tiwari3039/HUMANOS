"""
Economy subsystem for the HUMANOS simulation.
Implements dynamic supply-and-demand price discovery, job markets, and trade mechanics.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
import numpy as np


@dataclass
class JobDefinition:
    title: str
    base_wage: float
    primary_location: str
    produced_resource: Optional[str]  # "food", "water", "goods", or None
    production_yield: float
    energy_cost: float
    required_openness: float = 0.0
    required_conscientiousness: float = 0.0


JOBS: Dict[str, JobDefinition] = {
    "Farmer": JobDefinition(
        title="Farmer",
        base_wage=12.0,
        primary_location="farm",
        produced_resource="food",
        production_yield=5.0,
        energy_cost=0.28,
        required_conscientiousness=0.3
    ),
    "WaterGatherer": JobDefinition(
        title="WaterGatherer",
        base_wage=10.0,
        primary_location="water_source",
        produced_resource="water",
        production_yield=6.0,
        energy_cost=0.24,
        required_conscientiousness=0.2
    ),
    "Merchant": JobDefinition(
        title="Merchant",
        base_wage=18.0,
        primary_location="market",
        produced_resource="goods",
        production_yield=2.0,
        energy_cost=0.18,
        required_openness=0.4
    ),
    "Artisan": JobDefinition(
        title="Artisan",
        base_wage=16.0,
        primary_location="market",
        produced_resource="goods",
        production_yield=1.5,
        energy_cost=0.22,
        required_openness=0.5
    ),
    "Scholar": JobDefinition(
        title="Scholar",
        base_wage=14.0,
        primary_location="community_area",
        produced_resource=None,
        production_yield=0.0,
        energy_cost=0.12,
        required_openness=0.6
    ),
    "Laborer": JobDefinition(
        title="Laborer",
        base_wage=8.0,
        primary_location="farm",
        produced_resource="food",
        production_yield=3.0,
        energy_cost=0.32,
        required_conscientiousness=0.1
    ),
    "Healer": JobDefinition(
        title="Healer",
        base_wage=15.0,
        primary_location="community_area",
        produced_resource=None,
        production_yield=0.0,
        energy_cost=0.16,
        required_conscientiousness=0.4
    ),
}


@dataclass
class MarketEconomy:
    """
    Manages market prices, currency circulation, trade volume, and economic shocks.
    """
    base_food_price: float = 4.0
    base_water_price: float = 2.5
    current_food_price: float = 4.0
    current_water_price: float = 2.5

    market_food_stock: float = 120.0
    market_water_stock: float = 150.0

    total_trade_volume_daily: float = 0.0
    total_trades_count_daily: int = 0
    trade_history: List[Dict[str, Any]] = field(default_factory=list)

    economic_multiplier: float = 1.0  # modified by boom / crash events

    def update_prices(self, population: int) -> None:
        """
        Dynamic price discovery based on supply vs demand ratio:
        Price = BasePrice * (ExpectedDemand / AvailableSupply) * EconomicMultiplier
        """
        expected_food_demand = max(10.0, population * 2.0)
        expected_water_demand = max(10.0, population * 3.0)

        # Ratio clamped between 0.3x and 4.0x
        food_ratio = expected_food_demand / max(1.0, self.market_food_stock)
        water_ratio = expected_water_demand / max(1.0, self.market_water_stock)

        self.current_food_price = round(
            float(np.clip(self.base_food_price * food_ratio * self.economic_multiplier, 1.0, 30.0)),
            2
        )
        self.current_water_price = round(
            float(np.clip(self.base_water_price * water_ratio * self.economic_multiplier, 0.5, 20.0)),
            2
        )

    def record_trade(self, buyer_id: str, seller_id: str, item: str, quantity: float, price_per_unit: float, day: int) -> None:
        total_val = quantity * price_per_unit
        self.total_trade_volume_daily += total_val
        self.total_trades_count_daily += 1
        self.trade_history.append({
            "day": day,
            "buyer": buyer_id,
            "seller": seller_id,
            "item": item,
            "quantity": quantity,
            "price": price_per_unit,
            "total": total_val
        })
        if len(self.trade_history) > 100:
            self.trade_history.pop(0)

    def reset_daily_stats(self) -> None:
        self.total_trade_volume_daily = 0.0
        self.total_trades_count_daily = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "food_price": self.current_food_price,
            "water_price": self.current_water_price,
            "market_food_stock": round(self.market_food_stock, 1),
            "market_water_stock": round(self.market_water_stock, 1),
            "daily_trade_volume": round(self.total_trade_volume_daily, 2),
            "daily_trades_count": self.total_trades_count_daily,
            "economic_multiplier": round(self.economic_multiplier, 2),
            "available_jobs": list(JOBS.keys()),
        }
