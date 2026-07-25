from dataclasses import dataclass, field
from typing import Optional, Dict, Any

@dataclass(frozen=True)
class Noogler:
    id: str
    name: str
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass(frozen=True)
class Team:
    id: str
    name: str
    capacity: int  # x_i vacancies
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass(frozen=True)
class VirtualSlot:
    team_id: str
    slot_index: int

    @property
    def slot_id(self) -> str:
        return f"{self.team_id}_slot_{self.slot_index}"
