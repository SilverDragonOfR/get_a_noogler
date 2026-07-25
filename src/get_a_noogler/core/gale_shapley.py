from typing import Dict, List, Tuple, Optional
from get_a_noogler.core.base import BaseMatchingStrategy
from get_a_noogler.models import PreferenceMatrix, AllocationResult
from get_a_noogler.evaluation.metrics import evaluate_allocation
from get_a_noogler.evaluation.explainer import generate_explanation

class GaleShapleyStrategy(BaseMatchingStrategy):
    def __init__(self, proposing_side: str = "noogler"):
        """
        proposing_side: 'noogler' (Noogler-optimal) or 'team' (Team-optimal)
        """
        self.proposing_side = proposing_side.lower()

    @property
    def name(self) -> str:
        return f"Gale-Shapley ({self.proposing_side.capitalize()}-Proposing)"

    @property
    def description(self) -> str:
        return (
            "Deferred Acceptance algorithm guaranteeing 100% stability (no blocking pairs). "
            f"Optimized for {self.proposing_side.capitalize()} satisfaction."
        )

    def solve(self, preferences: PreferenceMatrix) -> AllocationResult:
        val_report = preferences.validate()
        if not val_report.is_valid:
            raise ValueError(f"Invalid preference matrix: {val_report.errors}")

        if self.proposing_side == "noogler":
            raw_matches = self._solve_noogler_proposing(preferences)
        else:
            raw_matches = self._solve_team_proposing(preferences)

        assignments = self._build_assignments(preferences, raw_matches)
        metrics = evaluate_allocation(preferences, assignments)
        explanation = generate_explanation(self.name, assignments, metrics, preferences)

        return AllocationResult(
            algorithm_name=self.name,
            assignments=assignments,
            metrics=metrics,
            explanation=explanation,
            metadata={"proposing_side": self.proposing_side},
        )

    def _solve_noogler_proposing(self, preferences: PreferenceMatrix) -> List[Tuple[str, str]]:
        team_capacities = {t.id: t.capacity for t in preferences.teams}
        # team_holds: team_id -> List of noogler_ids provisionally accepted
        team_holds: Dict[str, List[str]] = {t.id: [] for t in preferences.teams}
        
        # Next team index each noogler will propose to
        noogler_next_prop_idx = {n.id: 0 for n in preferences.nooglers}
        unmatched_nooglers = [n.id for n in preferences.nooglers]

        while unmatched_nooglers:
            n_id = unmatched_nooglers.pop(0)
            n_pref = preferences.noogler_preferences[n_id]
            
            # Find next team to propose to
            t_idx = noogler_next_prop_idx[n_id]
            t_id = n_pref[t_idx]
            noogler_next_prop_idx[n_id] += 1

            current_holds = team_holds[t_id]
            capacity = team_capacities[t_id]

            if len(current_holds) < capacity:
                current_holds.append(n_id)
            else:
                # Compare n_id with current holds based on team preference
                t_pref = preferences.team_preferences[t_id]
                # Find worst among current holds
                worst_n_id = max(current_holds, key=lambda candidate: t_pref.index(candidate))
                
                if t_pref.index(n_id) < t_pref.index(worst_n_id):
                    # Accept n_id, reject worst_n_id
                    current_holds.remove(worst_n_id)
                    current_holds.append(n_id)
                    unmatched_nooglers.append(worst_n_id)
                else:
                    # Reject n_id
                    unmatched_nooglers.append(n_id)

        raw_matches = []
        for t_id, n_list in team_holds.items():
            for n_id in n_list:
                raw_matches.append((n_id, t_id))
        return raw_matches

    def _solve_team_proposing(self, preferences: PreferenceMatrix) -> List[Tuple[str, str]]:
        # Flatten team virtual slots
        virtual_slots = []
        for t in preferences.teams:
            for slot_idx in range(t.capacity):
                virtual_slots.append((t.id, slot_idx))

        slot_next_prop_idx = {s: 0 for s in range(len(virtual_slots))}
        unmatched_slots = list(range(len(virtual_slots)))
        noogler_holds: Dict[str, Tuple[str, int]] = {}  # noogler_id -> (team_id, slot_index)

        while unmatched_slots:
            slot_idx = unmatched_slots.pop(0)
            t_id, _ = virtual_slots[slot_idx]
            t_pref = preferences.team_preferences[t_id]

            target_n_idx = slot_next_prop_idx[slot_idx]
            n_id = t_pref[target_n_idx]
            slot_next_prop_idx[slot_idx] += 1

            n_pref = preferences.noogler_preferences[n_id]

            if n_id not in noogler_holds:
                noogler_holds[n_id] = (t_id, slot_idx)
            else:
                curr_t_id, curr_slot_idx = noogler_holds[n_id]
                if n_pref.index(t_id) < n_pref.index(curr_t_id):
                    noogler_holds[n_id] = (t_id, slot_idx)
                    unmatched_slots.append(curr_slot_idx)
                else:
                    unmatched_slots.append(slot_idx)

        return [(n_id, t_id) for n_id, (t_id, _) in noogler_holds.items()]
