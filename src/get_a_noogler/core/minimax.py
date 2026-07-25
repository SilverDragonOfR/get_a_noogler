from typing import List, Tuple, Dict, Set, Optional
from get_a_noogler.core.base import BaseMatchingStrategy
from get_a_noogler.models import PreferenceMatrix, AllocationResult
from get_a_noogler.evaluation.metrics import evaluate_allocation
from get_a_noogler.evaluation.explainer import generate_explanation

def hopcroft_karp(u_nodes: List[int], v_nodes: List[int], adj: Dict[int, List[int]]) -> Tuple[int, Dict[int, Optional[int]]]:
    """Pure Python Hopcroft-Karp Maximum Bipartite Matching algorithm."""
    pair_u: Dict[int, Optional[int]] = {u: None for u in u_nodes}
    pair_v: Dict[int, Optional[int]] = {v: None for v in v_nodes}
    dist: Dict[Optional[int], float] = {}

    def bfs() -> bool:
        queue = []
        for u in u_nodes:
            if pair_u[u] is None:
                dist[u] = 0
                queue.append(u)
            else:
                dist[u] = float('inf')
        dist[None] = float('inf')

        while queue:
            u = queue.pop(0)
            if dist[u] < dist[None]:
                for v in adj.get(u, []):
                    u_next = pair_v[v]
                    if dist[u_next] == float('inf'):
                        dist[u_next] = dist[u] + 1
                        queue.append(u_next)
        return dist[None] != float('inf')

    def dfs(u: Optional[int]) -> bool:
        if u is not None:
            for v in adj.get(u, []):
                u_next = pair_v[v]
                if dist[u_next] == dist[u] + 1:
                    if dfs(u_next):
                        pair_v[v] = u
                        pair_u[u] = v
                        return True
            dist[u] = float('inf')
            return False
        return True

    matching_size = 0
    while bfs():
        for u in u_nodes:
            if pair_u[u] is None:
                if dfs(u):
                    matching_size += 1
    return matching_size, pair_u

class MinimaxStrategy(BaseMatchingStrategy):
    def __init__(self, mode: str = "max_rank"):
        self.mode = mode

    @property
    def name(self) -> str:
        return "Minimax Matching (Bottleneck Optimisation)"

    @property
    def description(self) -> str:
        return (
            "Minimizes the maximum worst-case rank/discontent assigned to any single individual or team."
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
        cost_matrix = [[0] * n_count for _ in range(n_count)]
        cost_values = set()

        for i, n_id in enumerate(noogler_ids):
            for j, (t_id, _) in enumerate(virtual_slots):
                r_p = preferences.get_noogler_rank(n_id, t_id)
                r_t = preferences.get_team_rank(t_id, n_id)
                c_val = max(r_p, r_t) if self.mode == "max_rank" else r_p + r_t
                cost_matrix[i][j] = c_val
                cost_values.add(c_val)

        # Binary search over unique cost threshold values
        unique_costs = sorted(list(cost_values))
        low = 0
        high = len(unique_costs) - 1
        best_matching: Dict[int, Optional[int]] = {}

        u_nodes = list(range(n_count))
        v_nodes = list(range(n_count))

        while low <= high:
            mid = (low + high) // 2
            threshold = unique_costs[mid]

            # Build adjacency list with edges <= threshold
            adj: Dict[int, List[int]] = {u: [] for u in u_nodes}
            for i in range(n_count):
                for j in range(n_count):
                    if cost_matrix[i][j] <= threshold:
                        adj[i].append(j)

            match_size, matching = hopcroft_karp(u_nodes, v_nodes, adj)

            if match_size == n_count:
                best_matching = matching
                high = mid - 1  # Try to minimize threshold further
            else:
                low = mid + 1   # Need larger threshold

        raw_matches = []
        for u, v in best_matching.items():
            if v is not None:
                n_id = noogler_ids[u]
                t_id, _ = virtual_slots[v]
                raw_matches.append((n_id, t_id))

        assignments = self._build_assignments(preferences, raw_matches)
        metrics = evaluate_allocation(preferences, assignments)
        explanation = generate_explanation(self.name, assignments, metrics, preferences)

        return AllocationResult(
            algorithm_name=self.name,
            assignments=assignments,
            metrics=metrics,
            explanation=explanation,
            metadata={"mode": self.mode, "bottleneck_threshold": metrics.bottleneck_rank},
        )
