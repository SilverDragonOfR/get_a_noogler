import random
from typing import List, Optional
from get_a_noogler.models import PreferenceMatrix, Noogler, Team

def generate_random_preferences(
    num_nooglers: int = 10, num_teams: int = 3, seed: Optional[int] = None
) -> PreferenceMatrix:
    """Generates random, valid preference matrix with randomly partitioned team capacities (summing to num_nooglers)."""
    if seed is not None:
        random.seed(seed)

    nooglers = [Noogler(id=f"n_{i+1}", name=f"Noogler {i+1}") for i in range(num_nooglers)]
    
    # Ensure num_teams is at most num_nooglers so each team gets capacity >= 1
    actual_num_teams = min(num_teams, num_nooglers)

    # Random partition of num_nooglers into actual_num_teams positive integers using Stars and Bars
    split_points = sorted(random.sample(range(1, num_nooglers), actual_num_teams - 1))
    cut_points = [0] + split_points + [num_nooglers]
    capacities = [cut_points[k+1] - cut_points[k] for k in range(actual_num_teams)]

    teams = [
        Team(id=f"t_{j+1}", name=f"Team {j+1}", capacity=capacities[j])
        for j in range(actual_num_teams)
    ]

    team_ids = [t.id for t in teams]
    noogler_ids = [n.id for n in nooglers]

    noogler_prefs = {}
    for n in nooglers:
        pref = team_ids.copy()
        random.shuffle(pref)
        noogler_prefs[n.id] = pref

    team_prefs = {}
    for t in teams:
        pref = noogler_ids.copy()
        random.shuffle(pref)
        team_prefs[t.id] = pref

    return PreferenceMatrix(
        nooglers=nooglers,
        teams=teams,
        noogler_preferences=noogler_prefs,
        team_preferences=team_prefs,
    )
