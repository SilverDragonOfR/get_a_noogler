import statistics
from typing import List, Dict
from get_a_noogler.models import PreferenceMatrix, SingleAssignment, AllocationMetrics

def evaluate_allocation(
    preferences: PreferenceMatrix, assignments: List[SingleAssignment]
) -> AllocationMetrics:
    noogler_ranks = [a.noogler_rank for a in assignments]
    team_ranks = [a.team_rank for a in assignments]

    total_borda = sum(a.total_rank for a in assignments)
    mean_noogler = statistics.mean(noogler_ranks) if noogler_ranks else 0.0
    mean_team = statistics.mean(team_ranks) if team_ranks else 0.0
    max_noogler = max(noogler_ranks) if noogler_ranks else 0
    max_team = max(team_ranks) if team_ranks else 0
    bottleneck = max(max(a.noogler_rank, a.team_rank) for a in assignments) if assignments else 0
    var_noogler = statistics.variance(noogler_ranks) if len(noogler_ranks) > 1 else 0.0

    # Blocking pair verification
    # Mapping of noogler_id -> assigned team_id
    assignment_map = {a.noogler_id: a.team_id for a in assignments}
    # Mapping of team_id -> List of assigned noogler_ids
    team_assigned: Dict[str, List[str]] = {t.id: [] for t in preferences.teams}
    for a in assignments:
        team_assigned[a.team_id].append(a.noogler_id)

    blocking_pairs = []
    for n in preferences.nooglers:
        curr_team = assignment_map[n.id]
        curr_n_rank = preferences.get_noogler_rank(n.id, curr_team)

        # Check teams preferred over curr_team
        for team in preferences.teams:
            if preferences.get_noogler_rank(n.id, team.id) < curr_n_rank:
                # Pair (n.id, team.id) is blocking if team prefers n.id over ANY currently assigned noogler
                t_pref = preferences.team_preferences[team.id]
                n_rank_in_team = t_pref.index(n.id)
                for assigned_n in team_assigned[team.id]:
                    if n_rank_in_team < t_pref.index(assigned_n):
                        blocking_pairs.append({
                            "noogler_id": n.id,
                            "noogler_name": n.name,
                            "team_id": team.id,
                            "team_name": team.name,
                            "reason": f"{n.name} prefers {team.name} over current match, and {team.name} prefers {n.name} over {assigned_n}."
                        })
                        break

    is_stable = len(blocking_pairs) == 0

    return AllocationMetrics(
        total_borda_score=total_borda,
        mean_noogler_rank=round(mean_noogler, 2),
        mean_team_rank=round(mean_team, 2),
        max_noogler_rank=max_noogler,
        max_team_rank=max_team,
        bottleneck_rank=bottleneck,
        variance_noogler_rank=round(var_noogler, 2),
        is_stable=is_stable,
        blocking_pairs_count=len(blocking_pairs),
        blocking_pairs=blocking_pairs,
    )
