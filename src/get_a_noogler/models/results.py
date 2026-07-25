from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any

@dataclass
class SingleAssignment:
    noogler_id: str
    noogler_name: str
    team_id: str
    team_name: str
    noogler_rank: int  # Rank given by Noogler to Team (1-based)
    team_rank: int     # Rank given by Team to Noogler (1-based)

    @property
    def total_rank(self) -> int:
        return self.noogler_rank + self.team_rank

    @property
    def max_rank(self) -> int:
        return max(self.noogler_rank, self.team_rank)

@dataclass
class AllocationMetrics:
    total_borda_score: int
    mean_noogler_rank: float
    mean_team_rank: float
    max_noogler_rank: int
    max_team_rank: int
    bottleneck_rank: int
    variance_noogler_rank: float
    is_stable: bool
    blocking_pairs_count: int
    blocking_pairs: List[Dict[str, str]] = field(default_factory=list)

@dataclass
class AllocationResult:
    algorithm_name: str
    assignments: List[SingleAssignment]
    metrics: AllocationMetrics
    explanation: str
    metadata: Dict[str, Any] = field(default_factory=dict)
