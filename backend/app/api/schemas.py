"""
Pydantic Schemas for HUMANOS API requests and responses.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class CreateSimulationRequest(BaseModel):
    seed: Optional[int] = Field(default=42, description="Random seed for deterministic simulation")
    agent_count: Optional[int] = Field(default=20, ge=2, le=50, description="Initial agent population")


class StepSimulationRequest(BaseModel):
    days: int = Field(default=1, ge=1, le=100, description="Number of daily cycles to step forward")


class TriggerEventRequest(BaseModel):
    event_type: str = Field(description="Type of event: food_shortage, drought, economic_boom, economic_crash, disease_outbreak, resource_discovery, festival")
    duration_days: int = Field(default=3, ge=1, le=30)
    severity: float = Field(default=1.0, ge=0.5, le=2.5)


class SimulationStatusResponse(BaseModel):
    status: str
    day: int
    is_running: bool
    population: int
    message: str


class EventTriggerResponse(BaseModel):
    success: bool
    event_name: str
    event_type: str
    description: str
    duration_days: int
