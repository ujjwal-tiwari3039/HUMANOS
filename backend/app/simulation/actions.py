"""
Actions subsystem for the HUMANOS simulation.
Implements action definitions, preconditions, execution semantics, and resulting impacts on agents, resources, and social networks.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple
import random


class ActionType(str, Enum):
    EAT = "eat"
    DRINK = "drink"
    SLEEP = "sleep"
    WORK = "work"
    BUY_FOOD = "buy_food"
    BUY_WATER = "buy_water"
    SELL_FOOD = "sell_food"
    GIVE_FOOD = "give_food"
    ASK_FOR_HELP = "ask_for_help"
    HELP_AGENT = "help_agent"
    TALK = "talk"
    FORM_FRIENDSHIP = "form_friendship"
    VISIT_MARKET = "visit_market"
    EXPLORE = "explore"
    STEAL = "steal"
    SHARE_RESOURCES = "share_resources"
    SAVE_MONEY = "save_money"
    SPEND_MONEY = "spend_money"
    CHANGE_JOB = "change_job"
    REST = "rest"


@dataclass
class ActionResult:
    """Outcome of an action execution."""
    success: bool
    action_type: ActionType
    actor_id: str
    target_id: Optional[str] = None
    location_id: str = ""
    details: str = ""
    
    # Resource deltas for actor
    actor_money_delta: float = 0.0
    actor_food_delta: float = 0.0
    actor_water_delta: float = 0.0

    # Resource deltas for target (if any)
    target_money_delta: float = 0.0
    target_food_delta: float = 0.0
    target_water_delta: float = 0.0

    # Need/Emotion updates for actor
    actor_hunger_delta: float = 0.0
    actor_thirst_delta: float = 0.0
    actor_energy_delta: float = 0.0
    actor_stress_delta: float = 0.0
    actor_happiness_delta: float = 0.0

    # Social memory to record
    memory_created: Optional[Dict[str, Any]] = None
    target_memory_created: Optional[Dict[str, Any]] = None

    # Relationship adjustments
    trust_delta: float = 0.0
    friendship_delta: float = 0.0
    rivalry_delta: float = 0.0
    fear_delta: float = 0.0


class ActionExecutor:
    """
    Executes chosen actions in the context of the World state and interacting Agents.
    """

    @staticmethod
    def execute(action_type: ActionType, actor: Any, world: Any, target_agent: Optional[Any] = None, rng: Optional[random.Random] = None) -> ActionResult:
        r = rng if rng is not None else random.Random()

        if action_type == ActionType.EAT:
            return ActionExecutor._exec_eat(actor, world)
        elif action_type == ActionType.DRINK:
            return ActionExecutor._exec_drink(actor, world)
        elif action_type == ActionType.SLEEP:
            return ActionExecutor._exec_sleep(actor, world)
        elif action_type == ActionType.WORK:
            return ActionExecutor._exec_work(actor, world, r)
        elif action_type == ActionType.BUY_FOOD:
            return ActionExecutor._exec_buy_food(actor, world)
        elif action_type == ActionType.BUY_WATER:
            return ActionExecutor._exec_buy_water(actor, world)
        elif action_type == ActionType.SELL_FOOD:
            return ActionExecutor._exec_sell_food(actor, world)
        elif action_type == ActionType.GIVE_FOOD:
            return ActionExecutor._exec_give_food(actor, target_agent, world)
        elif action_type == ActionType.ASK_FOR_HELP:
            return ActionExecutor._exec_ask_help(actor, target_agent, world, r)
        elif action_type == ActionType.TALK:
            return ActionExecutor._exec_talk(actor, target_agent, world, r)
        elif action_type == ActionType.FORM_FRIENDSHIP:
            return ActionExecutor._exec_form_friendship(actor, target_agent, world, r)
        elif action_type == ActionType.EXPLORE:
            return ActionExecutor._exec_explore(actor, world, r)
        elif action_type == ActionType.STEAL:
            return ActionExecutor._exec_steal(actor, target_agent, world, r)
        elif action_type == ActionType.SHARE_RESOURCES:
            return ActionExecutor._exec_share_resources(actor, target_agent, world)
        elif action_type == ActionType.CHANGE_JOB:
            return ActionExecutor._exec_change_job(actor, world, r)
        elif action_type == ActionType.SPEND_MONEY:
            return ActionExecutor._exec_spend_money(actor, world)
        elif action_type == ActionType.SAVE_MONEY:
            return ActionExecutor._exec_save_money(actor, world)
        else:
            return ActionExecutor._exec_rest(actor, world)

    # ------------------- Action Implementations -------------------

    @staticmethod
    def _exec_eat(actor: Any, world: Any) -> ActionResult:
        if actor.resources.food >= 1.0:
            actor.resources.food -= 1.0
            actor.needs.satisfy_hunger(0.45)
            actor.emotions.happiness = min(1.0, actor.emotions.happiness + 0.1)
            actor.emotions.stress = max(0.0, actor.emotions.stress - 0.08)
            return ActionResult(
                success=True,
                action_type=ActionType.EAT,
                actor_id=actor.identity.id,
                location_id=actor.current_location_id,
                details=f"{actor.identity.name} ate a wholesome meal from personal supplies.",
                actor_food_delta=-1.0,
                actor_hunger_delta=-0.45,
                actor_happiness_delta=0.10
            )
        return ActionResult(
            success=False,
            action_type=ActionType.EAT,
            actor_id=actor.identity.id,
            location_id=actor.current_location_id,
            details=f"{actor.identity.name} wanted to eat but had no food stored."
        )

    @staticmethod
    def _exec_drink(actor: Any, world: Any) -> ActionResult:
        # Check personal water or water at water source
        if actor.resources.water >= 1.0:
            actor.resources.water -= 1.0
            actor.needs.satisfy_thirst(0.60)
            return ActionResult(
                success=True,
                action_type=ActionType.DRINK,
                actor_id=actor.identity.id,
                location_id=actor.current_location_id,
                details=f"{actor.identity.name} drank fresh water from personal canteen.",
                actor_water_delta=-1.0,
                actor_thirst_delta=-0.60
            )
        elif actor.current_location_id == "water_source" and world.locations["water_source"].available_water >= 1.0:
            world.locations["water_source"].available_water -= 1.0
            actor.needs.satisfy_thirst(0.60)
            return ActionResult(
                success=True,
                action_type=ActionType.DRINK,
                actor_id=actor.identity.id,
                location_id=actor.current_location_id,
                details=f"{actor.identity.name} drank directly from the village spring.",
                actor_thirst_delta=-0.60
            )
        return ActionResult(
            success=False,
            action_type=ActionType.DRINK,
            actor_id=actor.identity.id,
            location_id=actor.current_location_id,
            details=f"{actor.identity.name} tried to drink but has no water available."
        )

    @staticmethod
    def _exec_sleep(actor: Any, world: Any) -> ActionResult:
        # Move to home location if not already there
        actor.current_location_id = "homes"
        energy_gained = actor.needs.sleep(8.0)
        actor.emotions.decay_towards_baseline(0.2)
        return ActionResult(
            success=True,
            action_type=ActionType.SLEEP,
            actor_id=actor.identity.id,
            location_id="homes",
            details=f"{actor.identity.name} slept comfortably in their quarters.",
            actor_energy_delta=energy_gained,
            actor_stress_delta=-0.25
        )

    @staticmethod
    def _exec_work(actor: Any, world: Any, r: random.Random) -> ActionResult:
        from .economy import JOBS
        job = JOBS.get(actor.identity.occupation, JOBS["Laborer"])
        
        # Relocate to workplace
        actor.current_location_id = job.primary_location
        actor.needs.apply_exertion(job.energy_cost)

        # Calculate wage modified by conscientiousness and economic climate
        efficiency = 0.8 + 0.4 * actor.personality.conscientiousness
        wage = round(job.base_wage * efficiency * world.economy.economic_multiplier, 2)
        actor.resources.money += wage

        # Resource generation
        if job.produced_resource == "food":
            yield_qty = job.production_yield * efficiency
            actor.resources.food += yield_qty
            world.locations["farm"].available_food += yield_qty * 0.5
            world.economy.market_food_stock += yield_qty * 0.5
        elif job.produced_resource == "water":
            yield_qty = job.production_yield * efficiency
            actor.resources.water += yield_qty
            world.locations["water_source"].available_water += yield_qty * 0.5
            world.economy.market_water_stock += yield_qty * 0.5

        actor.emotions.on_work_success(wage)

        return ActionResult(
            success=True,
            action_type=ActionType.WORK,
            actor_id=actor.identity.id,
            location_id=job.primary_location,
            details=f"{actor.identity.name} worked as {job.title}, earning {wage} coins.",
            actor_money_delta=wage,
            actor_energy_delta=-job.energy_cost
        )

    @staticmethod
    def _exec_buy_food(actor: Any, world: Any) -> ActionResult:
        actor.current_location_id = "market"
        price = world.economy.current_food_price
        if actor.resources.money >= price and world.economy.market_food_stock >= 1.0:
            actor.resources.money -= price
            actor.resources.food += 1.0
            world.economy.market_food_stock -= 1.0
            world.economy.record_trade(actor.identity.id, "market", "food", 1.0, price, world.day)
            actor.emotions.happiness = min(1.0, actor.emotions.happiness + 0.05)
            return ActionResult(
                success=True,
                action_type=ActionType.BUY_FOOD,
                actor_id=actor.identity.id,
                location_id="market",
                details=f"{actor.identity.name} purchased food at the market for {price} coins.",
                actor_money_delta=-price,
                actor_food_delta=1.0
            )
        return ActionResult(
            success=False,
            action_type=ActionType.BUY_FOOD,
            actor_id=actor.identity.id,
            location_id="market",
            details=f"{actor.identity.name} lacked funds or market had no food available."
        )

    @staticmethod
    def _exec_buy_water(actor: Any, world: Any) -> ActionResult:
        actor.current_location_id = "market"
        price = world.economy.current_water_price
        if actor.resources.money >= price and world.economy.market_water_stock >= 1.0:
            actor.resources.money -= price
            actor.resources.water += 1.0
            world.economy.market_water_stock -= 1.0
            world.economy.record_trade(actor.identity.id, "market", "water", 1.0, price, world.day)
            return ActionResult(
                success=True,
                action_type=ActionType.BUY_WATER,
                actor_id=actor.identity.id,
                location_id="market",
                details=f"{actor.identity.name} bought water at the market for {price} coins.",
                actor_money_delta=-price,
                actor_water_delta=1.0
            )
        return ActionResult(
            success=False,
            action_type=ActionType.BUY_WATER,
            actor_id=actor.identity.id,
            location_id="market",
            details=f"{actor.identity.name} could not purchase water due to cost or scarcity."
        )

    @staticmethod
    def _exec_sell_food(actor: Any, world: Any) -> ActionResult:
        actor.current_location_id = "market"
        price = round(world.economy.current_food_price * 0.85, 2)
        if actor.resources.food >= 1.0:
            actor.resources.food -= 1.0
            actor.resources.money += price
            world.economy.market_food_stock += 1.0
            world.economy.record_trade("market", actor.identity.id, "food", 1.0, price, world.day)
            return ActionResult(
                success=True,
                action_type=ActionType.SELL_FOOD,
                actor_id=actor.identity.id,
                location_id="market",
                details=f"{actor.identity.name} sold surplus food at the market for {price} coins.",
                actor_food_delta=-1.0,
                actor_money_delta=price
            )
        return ActionResult(
            success=False,
            action_type=ActionType.SELL_FOOD,
            actor_id=actor.identity.id,
            location_id="market",
            details=f"{actor.identity.name} had no food to sell."
        )

    @staticmethod
    def _exec_give_food(actor: Any, target: Optional[Any], world: Any) -> ActionResult:
        if not target or actor.resources.food < 1.0:
            return ActionResult(
                success=False,
                action_type=ActionType.GIVE_FOOD,
                actor_id=actor.identity.id,
                details=f"{actor.identity.name} could not give food (insufficient food or invalid recipient)."
            )

        actor.resources.food -= 1.0
        target.resources.food += 1.0

        # Relationship updates
        world.relationships.on_help(actor.identity.id, target.identity.id, world.day)
        
        # Emotions
        target.emotions.on_helped(actor.personality.agreeableness)
        actor.emotions.happiness = min(1.0, actor.emotions.happiness + 0.15)
        actor.emotions.stress = max(0.0, actor.emotions.stress - 0.05)

        # Memories
        mem_actor = {
            "agent_id": actor.identity.id,
            "target_id": target.identity.id,
            "event_type": "altruism",
            "description": f"I generously gave food to {target.identity.name}.",
            "importance": 0.65,
            "emotional_value": 0.70,
            "trust_delta": 0.05,
            "friendship_delta": 0.10
        }
        mem_target = {
            "agent_id": target.identity.id,
            "target_id": actor.identity.id,
            "event_type": "received_help",
            "description": f"{actor.identity.name} saved me by gifting me food.",
            "importance": 0.85,
            "emotional_value": 0.90,
            "trust_delta": 0.20,
            "friendship_delta": 0.18
        }

        return ActionResult(
            success=True,
            action_type=ActionType.GIVE_FOOD,
            actor_id=actor.identity.id,
            target_id=target.identity.id,
            location_id=actor.current_location_id,
            details=f"{actor.identity.name} gave food to {target.identity.name}.",
            actor_food_delta=-1.0,
            target_food_delta=1.0,
            memory_created=mem_actor,
            target_memory_created=mem_target,
            trust_delta=0.15,
            friendship_delta=0.15
        )

    @staticmethod
    def _exec_ask_help(actor: Any, target: Optional[Any], world: Any, r: random.Random) -> ActionResult:
        if not target:
            return ActionResult(success=False, action_type=ActionType.ASK_FOR_HELP, actor_id=actor.identity.id, details="No target specified.")

        rel = world.relationships.get_relationship(target.identity.id, actor.identity.id)
        
        # Target evaluates request based on resources, friendship, trust, and agreeableness
        willingness = (
            rel.trust * 0.35 +
            rel.friendship * 0.35 +
            target.personality.agreeableness * 0.30 -
            (1.0 if target.resources.food <= 1.0 and target.resources.money <= 5.0 else 0.0)
        )

        if willingness > 0.15 and (target.resources.food >= 1.0 or target.resources.money >= 5.0):
            # Target helps!
            if target.resources.food >= 1.0:
                target.resources.food -= 1.0
                actor.resources.food += 1.0
                detail_str = f"{target.identity.name} agreed to help and gave food to {actor.identity.name}."
            else:
                target.resources.money -= 5.0
                actor.resources.money += 5.0
                detail_str = f"{target.identity.name} agreed to help and gave 5 coins to {actor.identity.name}."

            world.relationships.on_help(target.identity.id, actor.identity.id, world.day)
            actor.emotions.on_helped(target.personality.agreeableness)

            mem_actor = {
                "agent_id": actor.identity.id,
                "target_id": target.identity.id,
                "event_type": "help_granted",
                "description": f"{target.identity.name} came to my aid when I asked for help.",
                "importance": 0.80,
                "emotional_value": 0.85,
                "trust_delta": 0.18,
                "friendship_delta": 0.15
            }
            return ActionResult(
                success=True,
                action_type=ActionType.ASK_FOR_HELP,
                actor_id=actor.identity.id,
                target_id=target.identity.id,
                location_id=actor.current_location_id,
                details=detail_str,
                memory_created=mem_actor,
                trust_delta=0.18,
                friendship_delta=0.15
            )
        else:
            # Target rejects request!
            world.relationships.on_rejection(actor.identity.id, target.identity.id, world.day)
            actor.emotions.on_rejected(actor.personality.neuroticism)

            mem_actor = {
                "agent_id": actor.identity.id,
                "target_id": target.identity.id,
                "event_type": "help_rejected",
                "description": f"{target.identity.name} refused to help me in my time of need.",
                "importance": 0.70,
                "emotional_value": -0.65,
                "trust_delta": -0.12,
                "rivalry_delta": 0.10
            }
            return ActionResult(
                success=False,
                action_type=ActionType.ASK_FOR_HELP,
                actor_id=actor.identity.id,
                target_id=target.identity.id,
                location_id=actor.current_location_id,
                details=f"{target.identity.name} refused to help {actor.identity.name}.",
                memory_created=mem_actor,
                trust_delta=-0.12,
                rivalry_delta=0.10
            )

    @staticmethod
    def _exec_talk(actor: Any, target: Optional[Any], world: Any, r: random.Random) -> ActionResult:
        if not target:
            return ActionResult(success=False, action_type=ActionType.TALK, actor_id=actor.identity.id, details="No conversation partner.")

        # Relocate both to community area if not nearby
        actor.current_location_id = "community_area"
        
        # Determine pleasantness of talk based on agreeableness compatibility
        compatibility = (actor.personality.agreeableness + target.personality.agreeableness) / 2.0
        pleasant = (r.random() < (0.6 + 0.3 * compatibility))

        world.relationships.on_conversation(actor.identity.id, target.identity.id, pleasant, world.day)
        
        if pleasant:
            actor.emotions.on_successful_social()
            target.emotions.on_successful_social()
            details = f"{actor.identity.name} and {target.identity.name} enjoyed a meaningful and pleasant conversation."
            mem_actor = {
                "agent_id": actor.identity.id,
                "target_id": target.identity.id,
                "event_type": "pleasant_talk",
                "description": f"I had a friendly conversation with {target.identity.name}.",
                "importance": 0.40,
                "emotional_value": 0.50,
                "friendship_delta": 0.08
            }
        else:
            actor.emotions.sadness = min(1.0, actor.emotions.sadness + 0.1)
            details = f"{actor.identity.name} and {target.identity.name} had an awkward disagreement during discussion."
            mem_actor = {
                "agent_id": actor.identity.id,
                "target_id": target.identity.id,
                "event_type": "disagreement",
                "description": f"{target.identity.name} and I had a heated argument.",
                "importance": 0.45,
                "emotional_value": -0.35,
                "rivalry_delta": 0.06
            }

        return ActionResult(
            success=pleasant,
            action_type=ActionType.TALK,
            actor_id=actor.identity.id,
            target_id=target.identity.id,
            location_id="community_area",
            details=details,
            memory_created=mem_actor,
            friendship_delta=0.08 if pleasant else -0.04
        )

    @staticmethod
    def _exec_form_friendship(actor: Any, target: Optional[Any], world: Any, r: random.Random) -> ActionResult:
        if not target:
            return ActionResult(success=False, action_type=ActionType.FORM_FRIENDSHIP, actor_id=actor.identity.id, details="No target.")

        world.relationships.modify_relationship(actor.identity.id, target.identity.id, trust_delta=0.20, friendship_delta=0.25, current_day=world.day)
        world.relationships.modify_relationship(target.identity.id, actor.identity.id, trust_delta=0.20, friendship_delta=0.25, current_day=world.day)
        actor.emotions.happiness = min(1.0, actor.emotions.happiness + 0.2)
        target.emotions.happiness = min(1.0, target.emotions.happiness + 0.2)

        mem = {
            "agent_id": actor.identity.id,
            "target_id": target.identity.id,
            "event_type": "friendship_formed",
            "description": f"I officially bonded and formed a close friendship with {target.identity.name}.",
            "importance": 0.80,
            "emotional_value": 0.85,
            "trust_delta": 0.20,
            "friendship_delta": 0.25
        }
        return ActionResult(
            success=True,
            action_type=ActionType.FORM_FRIENDSHIP,
            actor_id=actor.identity.id,
            target_id=target.identity.id,
            location_id=actor.current_location_id,
            details=f"{actor.identity.name} and {target.identity.name} forged an alliance of mutual friendship.",
            memory_created=mem,
            trust_delta=0.20,
            friendship_delta=0.25
        )

    @staticmethod
    def _exec_explore(actor: Any, world: Any, r: random.Random) -> ActionResult:
        actor.needs.apply_exertion(0.15)
        actor.emotions.happiness = min(1.0, actor.emotions.happiness + 0.1)
        
        # Chance to discover wild forage
        found_food = r.random() < (0.35 + 0.2 * actor.personality.openness)
        if found_food:
            actor.resources.food += 1.0
            details = f"{actor.identity.name} explored the surrounding valleys and discovered wild edible berries."
        else:
            details = f"{actor.identity.name} explored the outskirts and gained geographical knowledge."

        return ActionResult(
            success=True,
            action_type=ActionType.EXPLORE,
            actor_id=actor.identity.id,
            location_id="farm",
            details=details,
            actor_food_delta=1.0 if found_food else 0.0,
            actor_energy_delta=-0.15
        )

    @staticmethod
    def _exec_steal(actor: Any, target: Optional[Any], world: Any, r: random.Random) -> ActionResult:
        if not target or (target.resources.food < 1.0 and target.resources.money < 4.0):
            # Try to steal from market instead
            if world.economy.market_food_stock >= 1.0 and r.random() < 0.5:
                world.economy.market_food_stock -= 1.0
                actor.resources.food += 1.0
                return ActionResult(
                    success=True,
                    action_type=ActionType.STEAL,
                    actor_id=actor.identity.id,
                    location_id="market",
                    details=f"{actor.identity.name} stealthily snatched food from an unattended market stall.",
                    actor_food_delta=1.0
                )
            return ActionResult(
                success=False,
                action_type=ActionType.STEAL,
                actor_id=actor.identity.id,
                details=f"{actor.identity.name} attempted theft but found no viable target or resources."
            )

        # Chance of getting caught depends on target conscientiousness vs actor risk/speed
        caught = r.random() < (0.4 + 0.4 * target.personality.conscientiousness)
        
        if caught:
            # Caught in the act!
            world.relationships.on_betrayal_or_steal(target.identity.id, actor.identity.id, world.day)
            target.emotions.on_betrayed_or_stolen_from(target.personality.neuroticism)
            actor.emotions.fear = min(1.0, actor.emotions.fear + 0.4)
            actor.emotions.stress = min(1.0, actor.emotions.stress + 0.3)

            mem_target = {
                "agent_id": target.identity.id,
                "target_id": actor.identity.id,
                "event_type": "theft_victim",
                "description": f"I caught {actor.identity.name} attempting to steal my provisions!",
                "importance": 0.90,
                "emotional_value": -0.90,
                "trust_delta": -0.40,
                "rivalry_delta": 0.40
            }
            mem_actor = {
                "agent_id": actor.identity.id,
                "target_id": target.identity.id,
                "event_type": "theft_caught",
                "description": f"I was caught attempting to steal from {target.identity.name}.",
                "importance": 0.85,
                "emotional_value": -0.70,
                "trust_delta": -0.30,
                "rivalry_delta": 0.30
            }
            return ActionResult(
                success=False,
                action_type=ActionType.STEAL,
                actor_id=actor.identity.id,
                target_id=target.identity.id,
                location_id=actor.current_location_id,
                details=f"{actor.identity.name} was caught stealing from {target.identity.name}!",
                memory_created=mem_actor,
                target_memory_created=mem_target,
                trust_delta=-0.35,
                rivalry_delta=0.35
            )
        else:
            # Successful theft
            stolen_food = 0.0
            stolen_money = 0.0
            if target.resources.food >= 1.0:
                target.resources.food -= 1.0
                actor.resources.food += 1.0
                stolen_food = 1.0
            elif target.resources.money >= 4.0:
                target.resources.money -= 4.0
                actor.resources.money += 4.0
                stolen_money = 4.0

            # Even if unseen, victim notices loss
            target.emotions.fear = min(1.0, target.emotions.fear + 0.2)
            target.emotions.stress = min(1.0, target.emotions.stress + 0.2)

            return ActionResult(
                success=True,
                action_type=ActionType.STEAL,
                actor_id=actor.identity.id,
                target_id=target.identity.id,
                location_id=actor.current_location_id,
                details=f"{actor.identity.name} secretly stole resources from {target.identity.name}.",
                actor_food_delta=stolen_food,
                actor_money_delta=stolen_money,
                target_food_delta=-stolen_food,
                target_money_delta=-stolen_money
            )

    @staticmethod
    def _exec_share_resources(actor: Any, target: Optional[Any], world: Any) -> ActionResult:
        if not target or actor.resources.water < 2.0:
            return ActionResult(success=False, action_type=ActionType.SHARE_RESOURCES, actor_id=actor.identity.id, details="Cannot share.")
        
        actor.resources.water -= 1.0
        target.resources.water += 1.0
        world.relationships.on_help(actor.identity.id, target.identity.id, world.day)
        return ActionResult(
            success=True,
            action_type=ActionType.SHARE_RESOURCES,
            actor_id=actor.identity.id,
            target_id=target.identity.id,
            location_id=actor.current_location_id,
            details=f"{actor.identity.name} shared fresh water supplies with {target.identity.name}.",
            actor_water_delta=-1.0,
            target_water_delta=1.0,
            trust_delta=0.12,
            friendship_delta=0.10
        )

    @staticmethod
    def _exec_change_job(actor: Any, world: Any, r: random.Random) -> ActionResult:
        from .economy import JOBS
        available = [j for j in JOBS.keys() if j != actor.identity.occupation]
        if not available:
            return ActionResult(success=False, action_type=ActionType.CHANGE_JOB, actor_id=actor.identity.id, details="No other jobs.")
        
        new_job = r.choice(available)
        old_job = actor.identity.occupation
        actor.identity.occupation = new_job
        actor.emotions.happiness = min(1.0, actor.emotions.happiness + 0.1)
        return ActionResult(
            success=True,
            action_type=ActionType.CHANGE_JOB,
            actor_id=actor.identity.id,
            location_id="market",
            details=f"{actor.identity.name} switched occupation from {old_job} to {new_job}.",
        )

    @staticmethod
    def _exec_spend_money(actor: Any, world: Any) -> ActionResult:
        if actor.resources.money >= 10.0:
            actor.resources.money -= 10.0
            actor.emotions.happiness = min(1.0, actor.emotions.happiness + 0.25)
            actor.emotions.stress = max(0.0, actor.emotions.stress - 0.15)
            return ActionResult(
                success=True,
                action_type=ActionType.SPEND_MONEY,
                actor_id=actor.identity.id,
                location_id="market",
                details=f"{actor.identity.name} treated themselves to luxury goods and leisure at the market.",
                actor_money_delta=-10.0,
                actor_happiness_delta=0.25
            )
        return ActionResult(success=False, action_type=ActionType.SPEND_MONEY, actor_id=actor.identity.id, details="Not enough money to spend on luxuries.")

    @staticmethod
    def _exec_save_money(actor: Any, world: Any) -> ActionResult:
        actor.emotions.stress = max(0.0, actor.emotions.stress - 0.05)
        return ActionResult(
            success=True,
            action_type=ActionType.SAVE_MONEY,
            actor_id=actor.identity.id,
            location_id="homes",
            details=f"{actor.identity.name} carefully budgeted and stored their financial savings.",
        )

    @staticmethod
    def _exec_rest(actor: Any, world: Any) -> ActionResult:
        actor.needs.energy = min(1.0, actor.needs.energy + 0.15)
        actor.emotions.stress = max(0.0, actor.emotions.stress - 0.05)
        return ActionResult(
            success=True,
            action_type=ActionType.REST,
            actor_id=actor.identity.id,
            location_id=actor.current_location_id,
            details=f"{actor.identity.name} rested quietly to regain strength.",
            actor_energy_delta=0.15
        )
