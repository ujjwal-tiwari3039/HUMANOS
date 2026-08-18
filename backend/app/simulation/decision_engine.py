"""
Decision Engine subsystem for the HUMANOS simulation.
Provides an extensible architecture separating decision algorithms (RuleBased vs future LLM).
Implements multi-attribute utility theory with memory conditioning, personality weighting, and risk assessment.
"""

from abc import ABC, abstractmethod
from typing import List, Tuple, Optional, Dict, Any
import numpy as np
import random
from .actions import ActionType


class DecisionEngine(ABC):
    """Abstract base class for agent decision-making."""

    @abstractmethod
    def decide(self, agent: Any, world: Any, rng: random.Random) -> Tuple[ActionType, Optional[Any]]:
        """
        Evaluate current state and return chosen (ActionType, target_agent).
        """
        pass


class RuleBasedDecisionEngine(DecisionEngine):
    """
    Cognitive Rule-Based Decision Engine using Multi-Attribute Utility Theory (MAUT).
    Weighs biological homeostasis, personality traits, goal hierarchies, episodic memories,
    and interpersonal relationship trust to select goal-maximizing actions.
    """

    def decide(self, agent: Any, world: Any, rng: random.Random) -> Tuple[ActionType, Optional[Any]]:
        candidates: List[Tuple[ActionType, Optional[Any], float]] = []

        # 1. Evaluate Basic Physiological Actions
        # EAT: High urgency when hungry
        if agent.resources.food >= 1.0 and agent.needs.hunger > 0.3:
            eat_utility = (agent.needs.hunger ** 1.3) * 8.0
            candidates.append((ActionType.EAT, None, eat_utility))

        # DRINK: High urgency when thirsty
        if (agent.resources.water >= 1.0 or (agent.current_location_id == "water_source" and world.locations["water_source"].available_water >= 1.0)) and agent.needs.thirst > 0.3:
            drink_utility = (agent.needs.thirst ** 1.3) * 8.5
            candidates.append((ActionType.DRINK, None, drink_utility))

        # BUY FOOD: Proactive provisioning when food supply is low
        if agent.resources.food < 2.0 and agent.resources.money >= world.economy.current_food_price and world.economy.market_food_stock >= 1.0:
            buy_food_utility = 2.0 + (2.0 - agent.resources.food) * 2.5 + agent.needs.hunger * 5.0
            candidates.append((ActionType.BUY_FOOD, None, buy_food_utility))

        # BUY WATER: Proactive provisioning when water supply is low
        if agent.resources.water < 2.0 and agent.resources.money >= world.economy.current_water_price and world.economy.market_water_stock >= 1.0:
            buy_water_utility = 2.0 + (2.0 - agent.resources.water) * 2.5 + agent.needs.thirst * 5.0
            candidates.append((ActionType.BUY_WATER, None, buy_water_utility))

        # SLEEP / REST: Regular restorative rest when energy dips
        if agent.needs.energy < 0.55:
            sleep_utility = ((1.0 - agent.needs.energy) ** 1.3) * 7.5
            candidates.append((ActionType.SLEEP, None, sleep_utility))
        else:
            candidates.append((ActionType.REST, None, 0.3))

        # 2. Evaluate Productive Work
        # Work utility increases with conscientiousness, ambition, and financial need
        work_utility = (
            1.8 +
            agent.personality.conscientiousness * 2.5 +
            agent.needs.ambition * 1.8 +
            max(0.0, (25.0 - agent.resources.money) * 0.1) -
            (1.0 - agent.needs.energy) * 2.0
        )
        if agent.needs.energy > 0.25 and agent.needs.hunger < 0.75 and agent.needs.thirst < 0.75:
            candidates.append((ActionType.WORK, None, max(0.2, work_utility)))

        # 3. Evaluate Commerce & Financial Management
        if agent.resources.food >= 3.0:
            sell_food_utility = 1.0 + agent.personality.conscientiousness * 1.0 + (15.0 - agent.resources.money) * 0.05
            candidates.append((ActionType.SELL_FOOD, None, max(0.1, sell_food_utility)))

        if agent.resources.money >= 30.0 and agent.personality.openness > 0.4:
            spend_utility = 0.5 + agent.personality.openness * 1.5 - agent.personality.conscientiousness * 0.8
            candidates.append((ActionType.SPEND_MONEY, None, max(0.05, spend_utility)))

        if agent.resources.money >= 15.0 and agent.personality.conscientiousness > 0.5:
            candidates.append((ActionType.SAVE_MONEY, None, 0.8 + agent.personality.conscientiousness * 1.2))

        # 4. Evaluate Exploration & Career
        if agent.personality.openness > 0.4 and agent.needs.energy > 0.4:
            explore_utility = 0.6 + agent.personality.openness * 2.0 - agent.emotions.fear * 1.5
            candidates.append((ActionType.EXPLORE, None, max(0.1, explore_utility)))

        if agent.personality.openness > 0.7 and agent.resources.money < 10.0:
            change_job_utility = 0.4 + agent.personality.openness * 1.5
            candidates.append((ActionType.CHANGE_JOB, None, max(0.1, change_job_utility)))

        # 5. Evaluate Social & Interpersonal Actions
        other_agents = [a for a in world.agents if a.identity.id != agent.identity.id and a.needs.health > 0.0]
        
        for other in other_agents:
            rel = world.relationships.get_relationship(agent.identity.id, other.identity.id)
            opinion = world.memory.get_opinion_summary(agent.identity.id, other.identity.id, world.day)

            # TALK / CONVERSATION
            talk_utility = (
                0.8 +
                agent.personality.extraversion * 3.0 +
                agent.personality.agreeableness * 1.5 +
                rel.friendship * 2.0 +
                rel.trust * 1.5 +
                opinion["net_sentiment"] * 0.8 -
                agent.emotions.fear * 1.5 -
                rel.rivalry * 2.5
            )
            if talk_utility > 0.3 and agent.needs.energy > 0.35:
                candidates.append((ActionType.TALK, other, max(0.1, talk_utility)))

            # FORM FRIENDSHIP
            if rel.trust > 0.15 and rel.friendship > 0.10:
                bond_utility = 1.5 + rel.friendship * 2.5 + agent.personality.agreeableness * 2.0
                candidates.append((ActionType.FORM_FRIENDSHIP, other, bond_utility))

            # GIVE FOOD / ALTRUISM
            if agent.resources.food >= 2.0 and other.needs.hunger > 0.5:
                altruism_utility = (
                    agent.personality.agreeableness * 3.0 +
                    rel.trust * 1.5 +
                    rel.friendship * 1.5 +
                    agent.emotions.gratitude * 1.0 -
                    (1.0 - agent.personality.agreeableness) * 1.5
                )
                if altruism_utility > 0.5:
                    candidates.append((ActionType.GIVE_FOOD, other, altruism_utility))

            # SHARE RESOURCES (WATER)
            if agent.resources.water >= 2.0 and other.needs.thirst > 0.5:
                share_utility = agent.personality.agreeableness * 2.5 + rel.trust * 1.2
                if share_utility > 0.5:
                    candidates.append((ActionType.SHARE_RESOURCES, other, share_utility))

            # ASK FOR HELP (Emergency or severe poverty)
            if (agent.needs.hunger > 0.65 or agent.resources.money < 2.0) and agent.resources.food < 1.0:
                # Base urgency
                ask_utility = (
                    (agent.needs.hunger ** 1.4) * 4.0 +
                    rel.trust * 2.5 +
                    rel.friendship * 2.0 +
                    opinion["trust_impact"] * 1.5 -
                    # Critical: if this target previously rejected them, sharply decrease probability!
                    (opinion["rejection_history"] * 3.5) -
                    (1.0 - agent.personality.extraversion) * 0.5
                )
                if ask_utility > 0.1:
                    candidates.append((ActionType.ASK_FOR_HELP, other, max(0.05, ask_utility)))

            # STEAL (Desperation or low agreeableness + high risk tolerance)
            theft_reward_incentive = 0.0
            if agent.needs.hunger > 0.75 and agent.resources.food == 0.0 and agent.resources.money < 2.0:
                # Starvation drive
                theft_reward_incentive = 3.5
            elif agent.personality.agreeableness < 0.25 and agent.personality.risk_tolerance > 0.6:
                # Opportunistic antisocial drive
                theft_reward_incentive = 1.5 + agent.personality.risk_tolerance * 2.0

            if theft_reward_incentive > 0.0:
                theft_cost_penalty = (
                    (1.0 - agent.personality.risk_tolerance) * 4.0 +
                    agent.personality.agreeableness * 6.0 +
                    agent.emotions.fear * 2.5 +
                    rel.trust * 3.0 +
                    rel.friendship * 3.0
                )
                net_theft_utility = theft_reward_incentive - theft_cost_penalty
                if net_theft_utility > 0.1:
                    candidates.append((ActionType.STEAL, other, net_theft_utility))

        if not candidates:
            return (ActionType.REST, None)

        # 6. Action Selection via Softmax Utility Sampling (Deterministic with RNG)
        utilities = np.array([max(0.01, c[2]) for c in candidates], dtype=np.float64)
        
        # Softmax temperature modulated by openness (higher openness = slight exploration)
        temperature = 0.25 + 0.15 * agent.personality.openness
        exp_u = np.exp(utilities / temperature)
        probs = exp_u / np.sum(exp_u)

        choice_idx = int(rng.choices(range(len(candidates)), weights=probs, k=1)[0])
        chosen = candidates[choice_idx]
        return (chosen[0], chosen[1])


class LLMDecisionEngine(DecisionEngine):
    """
    Pluggable LLM-based Decision Engine interface for Phase 2.
    Formats agent persona, sensory perceptions, and memory into structured prompt for LLM agent selection.
    """

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key

    def decide(self, agent: Any, world: Any, rng: random.Random) -> Tuple[ActionType, Optional[Any]]:
        # Phase 2 placeholder: seamlessly falls back to RuleBasedDecisionEngine
        fallback = RuleBasedDecisionEngine()
        return fallback.decide(agent, world, rng)
