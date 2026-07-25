from typing import Dict, Any, List, Optional
from get_a_noogler.io import parse_dict_input, generate_random_preferences
from get_a_noogler.core import get_strategy, list_available_strategies

ALL_ALGORITHMS = ["gale-shapley", "linear-sum", "squared-loss", "minimax"]

def tool_validate_preferences(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validates that preference input schema is complete and capacities sum to number of Nooglers.
    Returns status and clarifying questions if invalid.
    """
    try:
        preferences = parse_dict_input(payload)
        report = preferences.validate()
        if report.is_valid:
            return {
                "valid": True,
                "noogler_count": len(preferences.nooglers),
                "team_count": len(preferences.teams),
                "total_vacancies": sum(t.capacity for t in preferences.teams),
                "message": "Input preference matrix is complete and valid.",
            }
        else:
            return {
                "valid": False,
                "errors": report.errors,
                "clarifying_questions": [
                    f"Validation issue: {err}" for err in report.errors
                ],
            }
    except Exception as e:
        return {
            "valid": False,
            "errors": [str(e)],
            "clarifying_questions": [
                "Could you please specify complete preference lists for all Nooglers and Teams, along with team capacities/vacancies?"
            ],
        }

def tool_allocate_nooglers(payload: Dict[str, Any], algorithm: str = "gale-shapley") -> Dict[str, Any]:
    """
    Executes Noogler-Team matching for a specified algorithm strategy.
    
    Supported algorithms:
    - 'gale-shapley': Many-to-One Deferred Acceptance (100% Stable, 0 blocking pairs).
    - 'linear-sum': Linear Ranking Minimisation (Global Social Welfare / Min total rank sum).
    - 'squared-loss': Squared Ranking Loss (Egalitarian / Variance-Minimising).
    - 'minimax': Minimax Matching (Worst-case bottleneck rank minimisation).
    """
    val_res = tool_validate_preferences(payload)
    if not val_res["valid"]:
        return val_res

    preferences = parse_dict_input(payload)
    strategy = get_strategy(algorithm)
    result = strategy.solve(preferences)

    noogler_map = {n.id: n.name for n in preferences.nooglers}
    team_map = {t.id: t.name for t in preferences.teams}

    return {
        "valid": True,
        "algorithm": result.algorithm_name,
        "input_summary": {
            "noogler_count": len(preferences.nooglers),
            "team_count": len(preferences.teams),
            "teams": [{"name": t.name, "capacity": t.capacity} for t in preferences.teams],
            "noogler_preferences": {
                n.name: [team_map[tid] for tid in preferences.noogler_preferences[n.id]]
                for n in preferences.nooglers
            },
            "team_preferences": {
                t.name: [noogler_map[nid] for nid in preferences.team_preferences[t.id]]
                for t in preferences.teams
            },
        },
        "assignments": [
            {
                "noogler": a.noogler_name,
                "team": a.team_name,
                "noogler_rank": a.noogler_rank,
                "team_rank": a.team_rank,
                "combined_rank": a.total_rank,
            }
            for a in result.assignments
        ],
        "metrics": {
            "total_borda_sum": result.metrics.total_borda_score,
            "mean_noogler_rank": result.metrics.mean_noogler_rank,
            "mean_team_rank": result.metrics.mean_team_rank,
            "is_stable": result.metrics.is_stable,
            "blocking_pairs_count": result.metrics.blocking_pairs_count,
            "worst_rank_bottleneck": result.metrics.bottleneck_rank,
        },
        "explanation": result.explanation,
    }

def tool_compare_algorithms(
    payload: Dict[str, Any], algorithms: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Runs specified matching algorithms (or ALL 4 algorithms by default) side-by-side
    and returns comparative trade-off metrics and detailed team assignments.
    """
    val_res = tool_validate_preferences(payload)
    if not val_res["valid"]:
        return val_res

    preferences = parse_dict_input(payload)
    target_algos = algorithms if algorithms and isinstance(algorithms, list) else ALL_ALGORITHMS

    comparison = {}
    for algo in target_algos:
        try:
            strat = get_strategy(algo)
            res = strat.solve(preferences)
            comparison[algo] = {
                "algorithm_name": res.algorithm_name,
                "metrics": {
                    "total_borda_sum": res.metrics.total_borda_score,
                    "is_stable": res.metrics.is_stable,
                    "blocking_pairs_count": res.metrics.blocking_pairs_count,
                    "mean_noogler_rank": res.metrics.mean_noogler_rank,
                    "mean_team_rank": res.metrics.mean_team_rank,
                    "worst_rank_bottleneck": res.metrics.bottleneck_rank,
                },
                "assignments": [
                    {
                        "noogler": a.noogler_name,
                        "team": a.team_name,
                        "noogler_rank": a.noogler_rank,
                        "team_rank": a.team_rank,
                        "combined_rank": a.total_rank,
                    }
                    for a in res.assignments
                ],
                "explanation": res.explanation,
            }
        except ValueError as e:
            comparison[algo] = {"error": str(e)}

    return {"valid": True, "algorithms_compared": list(comparison.keys()), "comparison": comparison}

def tool_generate_demo_data(num_nooglers: int = 10, num_teams: int = 3, seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Generates a synthetic preference dataset with num_nooglers, num_teams, and randomly partitioned team capacities.
    """
    prefs = generate_random_preferences(num_nooglers=num_nooglers, num_teams=num_teams, seed=seed)
    return {
        "nooglers": [{"id": n.id, "name": n.name} for n in prefs.nooglers],
        "teams": [{"id": t.id, "name": t.name, "capacity": t.capacity} for t in prefs.teams],
        "noogler_preferences": prefs.noogler_preferences,
        "team_preferences": prefs.team_preferences,
    }

def tool_list_algorithms() -> Dict[str, Any]:
    """
    Returns available matching algorithms and their optimization goals.
    """
    result = {}
    for algo_key in ALL_ALGORITHMS:
        strat = get_strategy(algo_key)
        result[algo_key] = {
            "name": strat.name,
            "description": strat.description,
        }
    return {"algorithms": result}
