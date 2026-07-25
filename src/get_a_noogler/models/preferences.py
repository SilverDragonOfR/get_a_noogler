from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional
from get_a_noogler.models.entities import Noogler, Team

@dataclass
class ValidationReport:
    is_valid: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

@dataclass
class PreferenceMatrix:
    nooglers: List[Noogler]
    teams: List[Team]
    noogler_preferences: Dict[str, List[str]]  # noogler_id -> ordered list of team_ids
    team_preferences: Dict[str, List[str]]     # team_id -> ordered list of noogler_ids

    def validate(self) -> ValidationReport:
        errors = []
        warnings = []

        noogler_ids = {n.id for n in self.nooglers}
        team_ids = {t.id for t in self.teams}
        total_vacancies = sum(t.capacity for t in self.teams)

        # 1. Capacity check
        if total_vacancies != len(self.nooglers):
            errors.append(
                f"Capacity mismatch: Total team vacancies ({total_vacancies}) must equal number of Nooglers ({len(self.nooglers)})."
            )

        # 2. Check noogler preference completeness
        for n_id in noogler_ids:
            if n_id not in self.noogler_preferences:
                errors.append(f"Noogler '{n_id}' has no preference list provided.")
            else:
                pref = self.noogler_preferences[n_id]
                if set(pref) != team_ids:
                    missing = team_ids - set(pref)
                    invalid = set(pref) - team_ids
                    if missing:
                        errors.append(f"Noogler '{n_id}' missing team preferences: {sorted(list(missing))}.")
                    if invalid:
                        errors.append(f"Noogler '{n_id}' specified unknown teams: {sorted(list(invalid))}.")

        # 3. Check team preference completeness
        for t_id in team_ids:
            if t_id not in self.team_preferences:
                errors.append(f"Team '{t_id}' has no preference list provided.")
            else:
                pref = self.team_preferences[t_id]
                if set(pref) != noogler_ids:
                    missing = noogler_ids - set(pref)
                    invalid = set(pref) - noogler_ids
                    if missing:
                        errors.append(f"Team '{t_id}' missing Noogler preferences: {sorted(list(missing))}.")
                    if invalid:
                        errors.append(f"Team '{t_id}' specified unknown Nooglers: {sorted(list(invalid))}.")

        return ValidationReport(is_valid=len(errors) == 0, errors=errors, warnings=warnings)

    def get_noogler_rank(self, noogler_id: str, team_id: str) -> int:
        """Returns 1-based rank given by Noogler to Team."""
        pref_list = self.noogler_preferences[noogler_id]
        return pref_list.index(team_id) + 1

    def get_team_rank(self, team_id: str, noogler_id: str) -> int:
        """Returns 1-based rank given by Team to Noogler."""
        pref_list = self.team_preferences[team_id]
        return pref_list.index(noogler_id) + 1
