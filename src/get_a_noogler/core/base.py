from abc import ABC, abstractmethod
from typing import Dict, List, Tuple
from get_a_noogler.models import PreferenceMatrix, AllocationResult, SingleAssignment

class BaseMatchingStrategy(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        """Unique identifier for the algorithm strategy."""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """Brief description of the strategy."""
        pass

    @abstractmethod
    def solve(self, preferences: PreferenceMatrix) -> AllocationResult:
        """Solves the matching problem and returns the allocation result."""
        pass

    def _build_assignments(
        self, preferences: PreferenceMatrix, raw_matches: List[Tuple[str, str]]
    ) -> List[SingleAssignment]:
        """Utility helper to transform (noogler_id, team_id) pairs into SingleAssignment objects."""
        noogler_map = {n.id: n for n in preferences.nooglers}
        team_map = {t.id: t for t in preferences.teams}

        assignments = []
        for n_id, t_id in raw_matches:
            noogler_rank = preferences.get_noogler_rank(n_id, t_id)
            team_rank = preferences.get_team_rank(t_id, n_id)

            assignments.append(
                SingleAssignment(
                    noogler_id=n_id,
                    noogler_name=noogler_map[n_id].name,
                    team_id=t_id,
                    team_name=team_map[t_id].name,
                    noogler_rank=noogler_rank,
                    team_rank=team_rank,
                )
            )
        return assignments
