from typing import List, Tuple
from get_a_noogler.core.base import BaseMatchingStrategy
from get_a_noogler.models import PreferenceMatrix, AllocationResult
from get_a_noogler.evaluation.metrics import evaluate_allocation
from get_a_noogler.evaluation.explainer import generate_explanation

try:
    from scipy.optimize import linear_sum_assignment
    import numpy as np
    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False

class LinearSumStrategy(BaseMatchingStrategy):
    def __init__(self, weight_noogler: float = 1.0, weight_team: float = 1.0):
        self.w_p = weight_noogler
        self.w_t = weight_team

    @property
    def name(self) -> str:
        return "Linear Ranking Minimisation (Global Social Welfare)"

    @property
    def description(self) -> str:
        return (
            "Minimizes total global rank sum across all Nooglers and teams. "
            "Provides maximum overall social efficiency."
        )

    def solve(self, preferences: PreferenceMatrix) -> AllocationResult:
        val_report = preferences.validate()
        if not val_report.is_valid:
            raise ValueError(f"Invalid preference matrix: {val_report.errors}")

        noogler_ids = [n.id for n in preferences.nooglers]
        virtual_slots: List[Tuple[str, int]] = []
        for t in preferences.teams:
            for s_idx in range(t.capacity):
                virtual_slots.append((t.id, s_idx))

        n_count = len(noogler_ids)
        cost_matrix = [[0.0] * n_count for _ in range(n_count)]

        for i, n_id in enumerate(noogler_ids):
            for j, (t_id, _) in enumerate(virtual_slots):
                r_p = preferences.get_noogler_rank(n_id, t_id)
                r_t = preferences.get_team_rank(t_id, n_id)
                cost_matrix[i][j] = self.w_p * r_p + self.w_t * r_t

        if HAS_SCIPY:
            row_ind, col_ind = linear_sum_assignment(np.array(cost_matrix))
            row_ind = row_ind.tolist()
            col_ind = col_ind.tolist()
        else:
            row_ind, col_ind = self._greedy_assignment(cost_matrix)

        raw_matches = []
        for r, c in zip(row_ind, col_ind):
            n_id = noogler_ids[r]
            t_id, _ = virtual_slots[c]
            raw_matches.append((n_id, t_id))

        assignments = self._build_assignments(preferences, raw_matches)
        metrics = evaluate_allocation(preferences, assignments)
        explanation = generate_explanation(self.name, assignments, metrics, preferences)

        return AllocationResult(
            algorithm_name=self.name,
            assignments=assignments,
            metrics=metrics,
            explanation=explanation,
            metadata={"weight_noogler": self.w_p, "weight_team": self.w_t},
        )

    def _greedy_assignment(self, cost_matrix: List[List[float]]) -> Tuple[List[int], List[int]]:
        """Greedy fallback matching if scipy is not installed."""
        n = len(cost_matrix)
        used_cols = set()
        row_ind, col_ind = [], []
        
        for r in range(n):
            best_c = -1
            best_val = float('inf')
            for c in range(n):
                if c not in used_cols and cost_matrix[r][c] < best_val:
                    best_val = cost_matrix[r][c]
                    best_c = c
            row_ind.append(r)
            col_ind.append(best_c)
            used_cols.add(best_c)
        return row_ind, col_ind
