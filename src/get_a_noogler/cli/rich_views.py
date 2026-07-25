from typing import List
from get_a_noogler.models import AllocationResult, PreferenceMatrix

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.markdown import Markdown
    HAS_RICH = True
except ImportError:
    HAS_RICH = False

def render_preference_matrix_terminal(preferences: PreferenceMatrix):
    """
    Renders input preference overview:
    - Number of Nooglers, number of Teams, team capacities.
    - Names of Nooglers and Teams.
    - Preferences specified by each Noogler (ordered list of team names using ' > ').
    - Preferences specified by each Team Manager (ordered list of Noogler names using ' > ').
    """
    noogler_map = {n.id: n.name for n in preferences.nooglers}
    team_map = {t.id: t.name for t in preferences.teams}

    if not HAS_RICH:
        print("\n" + "=" * 80)
        print(" 📋 INPUT DATA & MUTUAL PREFERENCES OVERVIEW")
        print("=" * 80)
        print(f"Total Nooglers (n): {len(preferences.nooglers)}")
        print(f"Total Teams (m):    {len(preferences.teams)}")
        print("\nTeams & Vacancies Setup:")
        for t in preferences.teams:
            print(f"  • {t.name:<22} (Capacity/Vacancies: {t.capacity})")

        print("\nNoogler Preference Rankings (Ordered Most -> Least Preferred Team):")
        for n in preferences.nooglers:
            t_ids = preferences.noogler_preferences[n.id]
            t_names = [team_map[tid] for tid in t_ids]
            print(f"  • {n.name:<20}: " + " > ".join(t_names))

        print("\nTeam Manager Preference Rankings (Ordered Most -> Least Preferred Noogler):")
        for t in preferences.teams:
            n_ids = preferences.team_preferences[t.id]
            n_names = [noogler_map[nid] for nid in n_ids]
            print(f"  • {t.name:<20}: " + " > ".join(n_names))
        print("=" * 80 + "\n")
        return

    console = Console()
    console.print("\n[bold cyan]📋 INPUT DATA & MUTUAL PREFERENCES OVERVIEW[/bold cyan]\n")
    
    # 1. Summary table of Teams and Capacities
    t_table = Table(title=f"Teams & Vacancies Setup ({len(preferences.nooglers)} Nooglers across {len(preferences.teams)} Teams)", show_header=True, header_style="bold green")
    t_table.add_column("Team ID", style="dim")
    t_table.add_column("Team Name", style="bold green")
    t_table.add_column("Vacancies (Capacity)", justify="right", style="bold yellow")
    for t in preferences.teams:
        t_table.add_row(t.id, t.name, str(t.capacity))
    console.print(t_table)

    # 2. Noogler Preferences Table
    n_table = Table(title="Noogler Preference Rankings (Most to Least Preferred Teams)", show_header=True, header_style="bold magenta")
    n_table.add_column("Noogler Name", style="bold cyan")
    n_table.add_column("Preference Ranking Order (Team Choices)", style="yellow")
    for n in preferences.nooglers:
        pref_t_ids = preferences.noogler_preferences[n.id]
        order_str = " > ".join([team_map[tid] for tid in pref_t_ids])
        n_table.add_row(n.name, order_str)
    console.print(n_table)

    # 3. Team Manager Preferences Table
    tm_table = Table(title="Team Manager Preference Rankings (Most to Least Preferred Nooglers)", show_header=True, header_style="bold blue")
    tm_table.add_column("Team Name", style="bold green")
    tm_table.add_column("Preference Ranking Order (Noogler Choices)", style="cyan")
    for t in preferences.teams:
        pref_n_ids = preferences.team_preferences[t.id]
        order_str = " > ".join([noogler_map[nid] for nid in pref_n_ids])
        tm_table.add_row(t.name, order_str)
    console.print(tm_table)
    console.print()

def render_result_terminal(result: AllocationResult):
    if not HAS_RICH:
        print(f"\n=== Allocation Result: {result.algorithm_name} ===")
        print(f"{'Noogler Name':<20} | {'Assigned Team':<20} | {'Noogler Rank':<12} | {'Team Rank':<10} | {'Combined Rank':<13}")
        print("-" * 85)
        for a in result.assignments:
            print(f"{a.noogler_name:<20} | {a.team_name:<20} | {a.noogler_rank:<12} | {a.team_rank:<10} | {a.total_rank:<13}")
        print("\nExplanation:\n", result.explanation)
        return

    console = Console()
    table = Table(title=f"Allocation Results: {result.algorithm_name}", show_header=True, header_style="bold magenta")
    table.add_column("Noogler Name", style="cyan")
    table.add_column("Assigned Team", style="green")
    table.add_column("Noogler Rank", justify="right", style="yellow")
    table.add_column("Team Rank", justify="right", style="blue")
    table.add_column("Combined Rank", justify="right", style="bold white")

    for a in result.assignments:
        table.add_row(a.noogler_name, a.team_name, str(a.noogler_rank), str(a.team_rank), str(a.total_rank))

    console.print(table)
    console.print(Panel(Markdown(result.explanation), title="Explanation & Reasoning", border_style="green"))

def render_comparison_terminal(results: List[AllocationResult]):
    if not HAS_RICH:
        print("\n" + "=" * 80)
        print(" === Multi-Algorithm Comparative Analysis Summary ===")
        print("=" * 80)
        for r in results:
            m = r.metrics
            print(f"[{r.algorithm_name}] Total Rank Sum: {m.total_borda_score} | Stable: {m.is_stable} | Bottleneck: {m.bottleneck_rank} | Mean Noogler Rank: {m.mean_noogler_rank}")

        print("\n" + "=" * 80)
        print(" === Detailed Assignments Per Algorithm ===")
        print("=" * 80)
        for r in results:
            print(f"\n--- {r.algorithm_name} ---")
            for a in r.assignments:
                print(f"  Noogler: {a.noogler_name:<18} -> Team: {a.team_name:<18} (Noogler Rank: {a.noogler_rank}, Team Rank: {a.team_rank})")
        return

    console = Console()
    
    # 1. Comparative summary table
    table = Table(title="Multi-Algorithm Comparative Summary", show_header=True, header_style="bold yellow")
    table.add_column("Algorithm", style="bold cyan")
    table.add_column("Total Rank Sum", justify="right")
    table.add_column("Stability", justify="center")
    table.add_column("Mean Noogler Rank", justify="right")
    table.add_column("Mean Team Rank", justify="right")
    table.add_column("Worst Rank (Bottleneck)", justify="right")

    for r in results:
        m = r.metrics
        stability_str = "[green]100% Stable[/green]" if m.is_stable else f"[red]{m.blocking_pairs_count} Blocking Pairs[/red]"
        table.add_row(
            r.algorithm_name,
            str(m.total_borda_score),
            stability_str,
            f"{m.mean_noogler_rank:.2f}",
            f"{m.mean_team_rank:.2f}",
            str(m.bottleneck_rank),
        )

    console.print(table)

    # 2. Render individual detailed assignment tables for each algorithm
    console.print("\n[bold underline yellow]Detailed Matching Assignments Per Algorithm:[/bold underline yellow]\n")
    for r in results:
        sub_table = Table(title=f"Matches: {r.algorithm_name}", show_header=True, header_style="bold blue")
        sub_table.add_column("Noogler Name", style="cyan")
        sub_table.add_column("Assigned Team", style="green")
        sub_table.add_column("Noogler Rank", justify="right", style="yellow")
        sub_table.add_column("Team Rank", justify="right", style="blue")
        sub_table.add_column("Combined Rank", justify="right", style="bold white")

        for a in r.assignments:
            sub_table.add_row(a.noogler_name, a.team_name, str(a.noogler_rank), str(a.team_rank), str(a.total_rank))

        console.print(sub_table)
        console.print(Panel(Markdown(r.explanation), title=f"Reasoning: {r.algorithm_name}", border_style="dim"))
