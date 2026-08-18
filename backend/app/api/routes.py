"""
FastAPI Route handlers for HUMANOS simulation endpoints.
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks, Query
from typing import Dict, Any, List, Optional
import asyncio

from ..simulation.world import World
from ..simulation.events import EventType
from .schemas import (
    CreateSimulationRequest,
    StepSimulationRequest,
    TriggerEventRequest,
    SimulationStatusResponse,
    EventTriggerResponse
)

router = APIRouter(prefix="/simulation", tags=["Simulation"])

# Global World Simulation Singleton
_world: Optional[World] = None
_runner_task: Optional[asyncio.Task] = None


def get_world() -> World:
    global _world
    if _world is None:
        _world = World(seed=42, agent_count=20)
    return _world


async def _background_simulation_loop():
    """Background task that runs simulation steps continuously when is_running is True."""
    global _world
    while _world and _world.is_running:
        _world.step()
        await asyncio.sleep(1.0)  # 1 step per second in auto mode


@router.post("/create", response_model=SimulationStatusResponse)
async def create_simulation(req: CreateSimulationRequest):
    global _world, _runner_task
    if _world and _world.is_running:
        _world.is_running = False
        if _runner_task:
            _runner_task.cancel()

    _world = World(seed=req.seed, agent_count=req.agent_count or 20)
    return SimulationStatusResponse(
        status="created",
        day=_world.day,
        is_running=_world.is_running,
        population=len([a for a in _world.agents if a.is_alive]),
        message=f"Simulation created with seed {req.seed} and {_world.metrics.get_latest()['population']} agents."
    )


@router.post("/start", response_model=SimulationStatusResponse)
async def start_simulation():
    global _runner_task
    w = get_world()
    if not w.is_running:
        w.is_running = True
        _runner_task = asyncio.create_task(_background_simulation_loop())

    return SimulationStatusResponse(
        status="running",
        day=w.day,
        is_running=w.is_running,
        population=len([a for a in w.agents if a.is_alive]),
        message="Simulation started running continuously."
    )


@router.post("/pause", response_model=SimulationStatusResponse)
async def pause_simulation():
    global _runner_task
    w = get_world()
    w.is_running = False
    if _runner_task:
        _runner_task.cancel()
        _runner_task = None

    return SimulationStatusResponse(
        status="paused",
        day=w.day,
        is_running=w.is_running,
        population=len([a for a in w.agents if a.is_alive]),
        message="Simulation paused."
    )


@router.post("/step")
async def step_simulation(req: Optional[StepSimulationRequest] = None):
    w = get_world()
    steps = req.days if req else 1
    last_res = None
    for _ in range(steps):
        last_res = w.step()

    return {
        "status": "stepped",
        "steps_executed": steps,
        "current_day": w.day,
        "latest_step": last_res,
        "state": w.get_state(),
    }


@router.post("/reset", response_model=SimulationStatusResponse)
async def reset_simulation(seed: Optional[int] = None):
    global _runner_task
    w = get_world()
    w.is_running = False
    if _runner_task:
        _runner_task.cancel()
        _runner_task = None

    w.reset(seed=seed)
    return SimulationStatusResponse(
        status="reset",
        day=w.day,
        is_running=w.is_running,
        population=len([a for a in w.agents if a.is_alive]),
        message="Simulation reset to Day 1."
    )


@router.get("/state")
async def get_state():
    w = get_world()
    return w.get_state()


@router.get("/agents")
async def list_agents():
    w = get_world()
    return {
        "count": len(w.agents),
        "agents": [a.to_dict(include_detailed_memory=False) for a in w.agents]
    }


@router.get("/agents/{agent_id}")
async def get_agent_detail(agent_id: str):
    w = get_world()
    agent = w.get_agent_by_id(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail=f"Agent '{agent_id}' not found.")
    return agent.to_dict(include_detailed_memory=True, world=w)


@router.get("/metrics")
async def get_metrics(limit: int = Query(default=50, ge=1, le=200)):
    w = get_world()
    return {
        "latest": w.metrics.get_latest(),
        "history": w.metrics.get_history(limit=limit),
    }


@router.get("/network")
async def get_social_network(threshold: float = Query(default=0.15, ge=0.0, le=1.0)):
    w = get_world()
    nodes = [
        {
            "id": a.identity.id,
            "name": a.identity.name,
            "occupation": a.identity.occupation,
            "happiness": round(a.emotions.happiness, 2),
            "stress": round(a.emotions.stress, 2),
            "wealth": round(a.resources.money + a.resources.food * 4.0 + a.resources.water * 2.5, 1),
            "location": a.current_location_id,
            "is_alive": a.is_alive
        }
        for a in w.agents
    ]
    edges = w.relationships.get_all_edges_for_visualization(threshold=threshold)
    return {
        "nodes": nodes,
        "edges": edges,
        "groups": w.relationships.detect_social_groups([a.identity.id for a in w.agents if a.is_alive])
    }


@router.get("/logs")
async def get_simulation_logs(limit: int = Query(default=15, ge=1, le=50)):
    w = get_world()
    return {
        "logs": w.daily_logs[-limit:]
    }


@router.post("/event", response_model=EventTriggerResponse)
async def trigger_event(req: TriggerEventRequest):
    w = get_world()
    try:
        ev_type = EventType(req.event_type.lower())
    except ValueError:
        valid_types = [e.value for e in EventType]
        raise HTTPException(
            status_code=400,
            detail=f"Invalid event type '{req.event_type}'. Valid types: {valid_types}"
        )

    event = w.events.trigger_event(
        event_type=ev_type,
        world=w,
        duration_days=req.duration_days,
        severity=req.severity
    )

    return EventTriggerResponse(
        success=True,
        event_name=event.name,
        event_type=event.event_type.value,
        description=event.description,
        duration_days=event.duration_days
    )
