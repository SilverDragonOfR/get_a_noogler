from get_a_noogler.models import SingleAssignment, AllocationMetrics, PreferenceMatrix

def generate_explanation(
    algorithm_name: str,
    assignments: list[SingleAssignment],
    metrics: AllocationMetrics,
    preferences: PreferenceMatrix,
) -> str:
    n_count = len(assignments)
    top_1_nooglers = sum(1 for a in assignments if a.noogler_rank == 1)
    top_1_pct = round((top_1_nooglers / n_count) * 100, 1) if n_count else 0.0

    lines = []
    lines.append(f"### Matching Allocation Summary ({algorithm_name})")
    lines.append(f"- **Total Nooglers Allocated**: {n_count}")
    lines.append(f"- **Stability Status**: {'100% Stable (No Blocking Pairs)' if metrics.is_stable else f'Unstable ({metrics.blocking_pairs_count} blocking pairs)'}")
    lines.append(f"- **Total Borda Rank Sum**: {metrics.total_borda_score}")
    lines.append(f"- **Average Noogler Preference Rank**: {metrics.mean_noogler_rank:.2f}")
    lines.append(f"- **Average Team Preference Rank**: {metrics.mean_team_rank:.2f}")
    lines.append(f"- **Worst Assigned Rank (Bottleneck)**: {metrics.bottleneck_rank}")
    lines.append(f"- **First-Choice Noogler Match Rate**: {top_1_pct}% ({top_1_nooglers}/{n_count})")
    lines.append("")
    lines.append("#### Algorithm Reasoning & Trade-off Analysis:")

    if "Gale-Shapley" in algorithm_name:
        lines.append(
            "Gale-Shapley was chosen to guarantee strict stability. No Noogler and team manager pair "
            "have an incentive to defect or bypass the super manager, ensuring a regret-free match."
        )
    elif "Linear" in algorithm_name:
        lines.append(
            "Linear Ranking Minimisation was chosen to maximize overall social welfare. It minimizes the sum "
            "of all participant preference ranks across the organization."
        )
    elif "Squared" in algorithm_name:
        lines.append(
            "Squared Ranking Loss was chosen to optimize for fairness. By penalizing worse ranks quadratically, "
            "it prevents any single Noogler or team from suffering an extremely bad match."
        )
    elif "Minimax" in algorithm_name:
        lines.append(
            "Minimax Matching was chosen to optimize the bottleneck. It guarantees that the worst-case rank assigned "
            "to any participant is minimized as low as mathematically possible."
        )

    if not metrics.is_stable and metrics.blocking_pairs:
        lines.append("")
        lines.append("⚠️ **Notice (Blocking Pairs)**:")
        for bp in metrics.blocking_pairs[:3]:
            lines.append(f"  - {bp['reason']}")

    return "\n".join(lines)
