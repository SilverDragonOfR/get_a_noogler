import sys
import os
import glob
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional

# Add src directory to sys.path if not present
src_dir = str(Path(__file__).resolve().parent.parent.parent)
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

from get_a_noogler.mcp.tools import (
    tool_allocate_nooglers,
    tool_compare_algorithms,
    tool_validate_preferences,
    tool_generate_demo_data,
    tool_list_algorithms,
)

def _try_import_fastmcp():
    try:
        from mcp.server.fastmcp import FastMCP
        return FastMCP
    except ImportError:
        try:
            from fastmcp import FastMCP
            return FastMCP
        except ImportError:
            return None

FastMCP = _try_import_fastmcp()

if FastMCP is None:
    # Auto-discover local virtual environment packages (e.g. ./venv or ./.venv)
    project_root = Path(src_dir).parent
    venv_site_packages = (
        glob.glob(str(project_root / "venv" / "lib" / "python*" / "site-packages")) +
        glob.glob(str(project_root / "venv" / "Lib" / "site-packages")) +
        glob.glob(str(project_root / ".venv" / "lib" / "python*" / "site-packages")) +
        glob.glob(str(project_root / ".venv" / "Lib" / "site-packages"))
    )
    for p in venv_site_packages:
        abs_p = os.path.abspath(p)
        if abs_p not in sys.path:
            sys.path.insert(0, abs_p)
    
    FastMCP = _try_import_fastmcp()

HAS_FASTMCP = FastMCP is not None

def _log_tool_call(tool_name: str, details: str = ""):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    info = f" ({details})" if details else ""
    sys.stderr.write(f"📥 [{timestamp}] [MCP SERVER] LLM invoked tool: '{tool_name}'{info}\n")
    sys.stderr.flush()

def create_mcp_server():
    if not HAS_FASTMCP:
        sys.stderr.write("⚠️ FastMCP package not found in current Python environment.\n")
        sys.stderr.write("💡 Please activate the virtual environment or run with python inside venv:\n")
        sys.stderr.write("   source venv/bin/activate && python3 src/get_a_noogler/mcp/server.py\n")
        sys.stderr.write("   OR: ./venv/bin/python3 src/get_a_noogler/mcp/server.py\n")
        sys.stderr.flush()
        return None

    mcp = FastMCP("get_a_noogler_matching_engine")

    @mcp.tool()
    def allocate_nooglers(data: Dict[str, Any], algorithm: str = "gale-shapley") -> Dict[str, Any]:
        """
        Allocate n Nooglers to m Teams based on preference orders using a specified algorithm.
        
        Args:
            data: Dictionary containing 'nooglers', 'teams' (with capacities), 'noogler_preferences', and 'team_preferences'.
            algorithm: Matching algorithm strategy. Options: 'gale-shapley' (100% stable), 'linear-sum' (social welfare min rank sum), 'squared-loss' (egalitarian variance min), 'minimax' (bottleneck min).
            
        Returns:
            Dictionary with team assignments, rank metrics, stability validation, and natural language explanation.
        """
        nooglers_count = len(data.get("nooglers", [])) if isinstance(data, dict) else 0
        _log_tool_call("allocate_nooglers", f"algorithm='{algorithm}', nooglers={nooglers_count}")
        return tool_allocate_nooglers(data, algorithm)

    @mcp.tool()
    def compare_matching_algorithms(
        data: Dict[str, Any], algorithms: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Run specified matching algorithms (or ALL 4 algorithms by default) side-by-side on the input dataset.
        
        Args:
            data: Dictionary containing 'nooglers', 'teams' (with capacities), 'noogler_preferences', and 'team_preferences'.
            algorithms: Optional list of algorithm keys to compare (e.g. ['gale-shapley', 'linear-sum']). If None, compares ALL 4 algorithms.
            
        Returns:
            Dictionary containing comparative metrics summary, team assignments, and trade-off explanations for each algorithm.
        """
        nooglers_count = len(data.get("nooglers", [])) if isinstance(data, dict) else 0
        algos_str = f"algorithms={algorithms}" if algorithms else "algorithms=ALL"
        _log_tool_call("compare_matching_algorithms", f"{algos_str}, nooglers={nooglers_count}")
        return tool_compare_algorithms(data, algorithms)

    @mcp.tool()
    def validate_preference_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate input preference data for schema completeness and team capacity alignment (sum of team capacities == n Nooglers).
        
        Args:
            data: Dictionary containing 'nooglers', 'teams', 'noogler_preferences', and 'team_preferences'.
            
        Returns:
            Validation status and structured clarifying questions if data is missing or capacities mismatch.
        """
        nooglers_count = len(data.get("nooglers", [])) if isinstance(data, dict) else 0
        _log_tool_call("validate_preference_data", f"nooglers={nooglers_count}")
        return tool_validate_preferences(data)

    @mcp.tool()
    def generate_demo_dataset(num_nooglers: int = 10, num_teams: int = 3, seed: Optional[int] = None) -> Dict[str, Any]:
        """
        Generate a synthetic benchmark preference dataset with randomly partitioned team capacities.
        
        Args:
            num_nooglers: Number of Nooglers (n). Default 10.
            num_teams: Number of Teams (m). Default 3.
            seed: Optional integer seed for reproducibility. If None, generates fresh random preferences.
            
        Returns:
            Dictionary containing valid 'nooglers', 'teams', 'noogler_preferences', and 'team_preferences'.
        """
        _log_tool_call("generate_demo_dataset", f"num_nooglers={num_nooglers}, num_teams={num_teams}, seed={seed}")
        return tool_generate_demo_data(num_nooglers, num_teams, seed)

    @mcp.tool()
    def list_matching_algorithms() -> Dict[str, Any]:
        """
        List all available matching strategies and their mathematical optimization goals.
        """
        _log_tool_call("list_matching_algorithms")
        return tool_list_algorithms()

    return mcp

if __name__ == "__main__":
    server = create_mcp_server()
    if server:
        sys.stderr.write("🚀 FastMCP 'get_a_noogler' Server is running and listening for LLM requests over stdio!\n")
        sys.stderr.write("📌 Available MCP Tools:\n")
        sys.stderr.write("   • allocate_nooglers\n")
        sys.stderr.write("   • compare_matching_algorithms\n")
        sys.stderr.write("   • validate_preference_data\n")
        sys.stderr.write("   • generate_demo_dataset\n")
        sys.stderr.write("   • list_matching_algorithms\n\n")
        sys.stderr.flush()
        server.run()

