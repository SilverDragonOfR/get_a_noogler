import sys
import json
import argparse
from pathlib import Path
from typing import Optional, List

# Add src directory to sys.path if not present
src_dir = str(Path(__file__).resolve().parent.parent.parent)
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

from get_a_noogler.io import (
    parse_json_file,
    parse_dict_input,
    generate_random_preferences,
    prompt_cli_manual_entry,
)
from get_a_noogler.core import get_strategy, list_available_strategies
from get_a_noogler.cli.rich_views import (
    render_result_terminal,
    render_comparison_terminal,
    render_preference_matrix_terminal,
)

DEFAULT_ALGOS = "gale-shapley,linear-sum,squared-loss,minimax"

def parse_algo_list(algo_str: str) -> List[str]:
    raw_list = [a.strip().lower() for a in algo_str.split(",") if a.strip()]
    return raw_list if raw_list else ["gale-shapley", "linear-sum", "squared-loss", "minimax"]

try:
    import typer
    HAS_TYPER = True
except ImportError:
    HAS_TYPER = False
    app = None

if HAS_TYPER:
    app = typer.Typer(
        name="get-a-noogler",
        help="A modular Noogler-Team matching platform using multi-algorithm preference optimization.",
        add_completion=False,
    )

    @app.command("run")
    def run_allocation(
        input_file: Optional[Path] = typer.Option(None, "--input", "-i"),
        algorithm: str = typer.Option("gale-shapley", "--algorithm", "-a"),
        demo: bool = typer.Option(False, "--demo", "-d"),
        manual: bool = typer.Option(False, "--manual", "-m", help="Interactively enter data via terminal."),
    ):
        if manual:
            payload = prompt_cli_manual_entry()
            preferences = parse_dict_input(payload)
        elif demo or input_file is None:
            preferences = generate_random_preferences(num_nooglers=10, num_teams=3)
        else:
            preferences = parse_json_file(input_file)
        
        render_preference_matrix_terminal(preferences)
        result = get_strategy(algorithm).solve(preferences)
        render_result_terminal(result)

    @app.command("compare")
    def compare_algorithms(
        input_file: Optional[Path] = typer.Option(None, "--input", "-i"),
        demo: bool = typer.Option(False, "--demo", "-d"),
        manual: bool = typer.Option(False, "--manual", "-m", help="Interactively enter data via terminal."),
        algorithms: str = typer.Option(DEFAULT_ALGOS, "--algorithms", "-algos", help="Comma-separated algorithms to compare."),
    ):
        if manual:
            payload = prompt_cli_manual_entry()
            preferences = parse_dict_input(payload)
        elif demo or input_file is None:
            preferences = generate_random_preferences(num_nooglers=10, num_teams=3)
        else:
            preferences = parse_json_file(input_file)
        
        render_preference_matrix_terminal(preferences)
        algo_names = parse_algo_list(algorithms)
        results = [get_strategy(a).solve(preferences) for a in algo_names]
        render_comparison_terminal(results)

    @app.command("interactive")
    def run_interactive(
        algorithm: str = typer.Option("gale-shapley", "--algorithm", "-a"),
        compare: bool = typer.Option(False, "--compare", "-c", help="Run multi-algorithm comparative analysis."),
        algorithms: str = typer.Option(DEFAULT_ALGOS, "--algorithms", "-algos", help="Comma-separated algorithms to compare if --compare is set."),
    ):
        """Interactively enter Noogler and Team preferences in the terminal."""
        payload = prompt_cli_manual_entry()
        preferences = parse_dict_input(payload)
        render_preference_matrix_terminal(preferences)
        if compare:
            algo_names = parse_algo_list(algorithms)
            results = [get_strategy(a).solve(preferences) for a in algo_names]
            render_comparison_terminal(results)
        else:
            result = get_strategy(algorithm).solve(preferences)
            render_result_terminal(result)

    @app.command("list")
    def list_algorithms():
        for s in list_available_strategies():
            strat = get_strategy(s)
            typer.echo(f"  • {strat.name}: {strat.description}")

def run_cli_argparse():
    parser = argparse.ArgumentParser(description="Get A Noogler: Multi-Algorithm Matching Platform")
    subparsers = parser.add_subparsers(dest="command")

    # Run command
    run_parser = subparsers.add_parser("run", help="Run matching for a specific algorithm.")
    run_parser.add_argument("--input", "-i", type=str, help="Path to input JSON preference file.")
    run_parser.add_argument("--algorithm", "-a", type=str, default="gale-shapley", help="Algorithm name.")
    run_parser.add_argument("--demo", "-d", action="store_true", help="Run with synthetic demo data.")
    run_parser.add_argument("--manual", "-m", action="store_true", help="Interactively enter data via terminal.")

    # Compare command
    comp_parser = subparsers.add_parser("compare", help="Run multi-algorithm comparative evaluation.")
    comp_parser.add_argument("--input", "-i", type=str, help="Path to input JSON preference file.")
    comp_parser.add_argument("--demo", "-d", action="store_true", help="Run with synthetic demo data.")
    comp_parser.add_argument("--manual", "-m", action="store_true", help="Interactively enter data via terminal.")
    comp_parser.add_argument("--algorithms", "-algos", type=str, default=DEFAULT_ALGOS, help="Comma-separated list of algorithms to compare.")

    # Interactive command
    inter_parser = subparsers.add_parser("interactive", help="Interactively prompt user for Noogler and Team preferences.")
    inter_parser.add_argument("--algorithm", "-a", type=str, default="gale-shapley", help="Algorithm name.")
    inter_parser.add_argument("--compare", "-c", action="store_true", help="Run multi-algorithm comparison.")
    inter_parser.add_argument("--algorithms", "-algos", type=str, default=DEFAULT_ALGOS, help="Comma-separated list of algorithms to compare.")

    # List command
    subparsers.add_parser("list", help="List available matching algorithms.")

    args = parser.parse_args()

    if args.command == "interactive":
        payload = prompt_cli_manual_entry()
        preferences = parse_dict_input(payload)
        render_preference_matrix_terminal(preferences)
        if getattr(args, "compare", False):
            algo_names = parse_algo_list(getattr(args, "algorithms", DEFAULT_ALGOS))
            results = [get_strategy(a).solve(preferences) for a in algo_names]
            render_comparison_terminal(results)
        else:
            algo = getattr(args, "algorithm", "gale-shapley")
            result = get_strategy(algo).solve(preferences)
            render_result_terminal(result)

    elif args.command == "run" or args.command is None:
        algorithm = getattr(args, "algorithm", "gale-shapley")
        demo = getattr(args, "demo", False)
        manual = getattr(args, "manual", False)
        input_file = getattr(args, "input", None)

        if manual:
            payload = prompt_cli_manual_entry()
            preferences = parse_dict_input(payload)
        elif demo or not input_file:
            print("Running with synthetic demo data (10 Nooglers, 3 Teams)...")
            preferences = generate_random_preferences(num_nooglers=10, num_teams=3)
        else:
            preferences = parse_json_file(input_file)

        render_preference_matrix_terminal(preferences)
        strategy = get_strategy(algorithm)
        result = strategy.solve(preferences)
        render_result_terminal(result)

    elif args.command == "compare":
        demo = getattr(args, "demo", False)
        manual = getattr(args, "manual", False)
        input_file = getattr(args, "input", None)

        if manual:
            payload = prompt_cli_manual_entry()
            preferences = parse_dict_input(payload)
        elif demo or not input_file:
            print("Running multi-algorithm comparison on synthetic demo data...")
            preferences = generate_random_preferences(num_nooglers=10, num_teams=3)
        else:
            preferences = parse_json_file(input_file)

        render_preference_matrix_terminal(preferences)
        algo_names = parse_algo_list(getattr(args, "algorithms", DEFAULT_ALGOS))
        results = [get_strategy(a).solve(preferences) for a in algo_names]
        render_comparison_terminal(results)

    elif args.command == "list":
        print("Available Matching Strategies:")
        for s in list_available_strategies():
            strat = get_strategy(s)
            print(f"  • {strat.name}: {strat.description}")

if __name__ == "__main__":
    if HAS_TYPER and len(sys.argv) > 1 and sys.argv[1] in ["run", "compare", "interactive", "list"]:
        app()
    else:
        run_cli_argparse()
