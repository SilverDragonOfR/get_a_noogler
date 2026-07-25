import sys
from pathlib import Path

# Add src directory to sys.path if not present
src_dir = str(Path(__file__).resolve().parent.parent / "src")
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

import pytest
from get_a_noogler.io import parse_dict_input
from get_a_noogler.core import get_strategy, list_available_strategies
from get_a_noogler.mcp.tools import (
    tool_allocate_nooglers,
    tool_compare_algorithms,
    tool_validate_preferences,
    tool_generate_demo_data,
    tool_list_algorithms,
)

@pytest.fixture
def sample_payload():
    return {
        "nooglers": ["Alice", "Bob", "Charlie", "David"],
        "teams": [
            {"id": "t1", "name": "Search", "capacity": 2},
            {"id": "t2", "name": "Ads", "capacity": 2}
        ],
        "noogler_preferences": {
            "Alice": ["t1", "t2"],
            "Bob": ["t2", "t1"],
            "Charlie": ["t1", "t2"],
            "David": ["t2", "t1"]
        },
        "team_preferences": {
            "t1": ["Alice", "Charlie", "Bob", "David"],
            "t2": ["Bob", "David", "Alice", "Charlie"]
        }
    }

def test_preference_validation(sample_payload):
    preferences = parse_dict_input(sample_payload)
    val_report = preferences.validate()
    assert val_report.is_valid is True

def test_gale_shapley(sample_payload):
    preferences = parse_dict_input(sample_payload)
    strategy = get_strategy("gale-shapley")
    result = strategy.solve(preferences)
    assert len(result.assignments) == 4
    assert result.metrics.is_stable is True

def test_linear_sum(sample_payload):
    preferences = parse_dict_input(sample_payload)
    strategy = get_strategy("linear-sum")
    result = strategy.solve(preferences)
    assert len(result.assignments) == 4
    assert result.metrics.total_borda_score > 0

def test_squared_loss(sample_payload):
    preferences = parse_dict_input(sample_payload)
    strategy = get_strategy("squared-loss")
    result = strategy.solve(preferences)
    assert len(result.assignments) == 4

def test_minimax(sample_payload):
    preferences = parse_dict_input(sample_payload)
    strategy = get_strategy("minimax")
    result = strategy.solve(preferences)
    assert len(result.assignments) == 4
    assert result.metrics.bottleneck_rank <= 2

def test_mcp_tools(sample_payload):
    res_alloc = tool_allocate_nooglers(sample_payload, algorithm="gale-shapley")
    assert res_alloc["valid"] is True
    assert len(res_alloc["assignments"]) == 4
    assert "input_summary" in res_alloc

    res_comp = tool_compare_algorithms(sample_payload)
    assert res_comp["valid"] is True
    assert len(res_comp["algorithms_compared"]) == 4
    assert "gale-shapley" in res_comp["comparison"]
    assert "assignments" in res_comp["comparison"]["gale-shapley"]

    res_demo = tool_generate_demo_data(num_nooglers=6, num_teams=2)
    assert len(res_demo["nooglers"]) == 6
    assert sum(t["capacity"] for t in res_demo["teams"]) == 6

    res_list = tool_list_algorithms()
    assert "gale-shapley" in res_list["algorithms"]

def test_mcp_server_creation():
    from get_a_noogler.mcp.server import create_mcp_server
    server = create_mcp_server()
    assert server is not None
    assert server.name == "get_a_noogler_matching_engine"
