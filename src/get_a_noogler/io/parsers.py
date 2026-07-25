import json
from typing import Dict, Any, Union
from pathlib import Path
from get_a_noogler.models import PreferenceMatrix, Noogler, Team

def parse_dict_input(data: Dict[str, Any]) -> PreferenceMatrix:
    """Parses a dictionary input into a PreferenceMatrix."""
    nooglers_raw = data.get("nooglers", [])
    teams_raw = data.get("teams", [])
    noogler_prefs_raw = data.get("noogler_preferences", {})
    team_prefs_raw = data.get("team_preferences", {})

    nooglers = []
    for item in nooglers_raw:
        if isinstance(item, str):
            nooglers.append(Noogler(id=item, name=item))
        elif isinstance(item, dict):
            nooglers.append(Noogler(id=item["id"], name=item.get("name", item["id"])))

    teams = []
    for item in teams_raw:
        if isinstance(item, dict):
            teams.append(
                Team(
                    id=item["id"],
                    name=item.get("name", item["id"]),
                    capacity=int(item.get("capacity", 1)),
                )
            )

    return PreferenceMatrix(
        nooglers=nooglers,
        teams=teams,
        noogler_preferences=noogler_prefs_raw,
        team_preferences=team_prefs_raw,
    )

def parse_json_file(file_path: Union[str, Path]) -> PreferenceMatrix:
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return parse_dict_input(data)
