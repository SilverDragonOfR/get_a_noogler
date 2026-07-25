from typing import Dict, Type, List
from get_a_noogler.core.base import BaseMatchingStrategy
from get_a_noogler.core.gale_shapley import GaleShapleyStrategy
from get_a_noogler.core.linear_sum import LinearSumStrategy
from get_a_noogler.core.squared_loss import SquaredLossStrategy
from get_a_noogler.core.minimax import MinimaxStrategy

STRATEGY_REGISTRY: Dict[str, Type[BaseMatchingStrategy]] = {
    "gale-shapley": GaleShapleyStrategy,
    "gale-shapley-noogler": lambda: GaleShapleyStrategy(proposing_side="noogler"),
    "gale-shapley-team": lambda: GaleShapleyStrategy(proposing_side="team"),
    "linear-sum": LinearSumStrategy,
    "squared-loss": SquaredLossStrategy,
    "minimax": MinimaxStrategy,
}

def get_strategy(name: str, **kwargs) -> BaseMatchingStrategy:
    name_clean = name.lower().strip()
    if name_clean not in STRATEGY_REGISTRY:
        available = ", ".join(list(STRATEGY_REGISTRY.keys()))
        raise ValueError(f"Unknown algorithm '{name}'. Available options: {available}")

    target = STRATEGY_REGISTRY[name_clean]
    if callable(target) and not isinstance(target, type):
        return target()
    return target(**kwargs)

def list_available_strategies() -> List[str]:
    return sorted(list(STRATEGY_REGISTRY.keys()))
