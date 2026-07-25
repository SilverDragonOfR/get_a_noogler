import sys
from pathlib import Path

# Add src directory to sys.path if not present
src_dir = str(Path(__file__).resolve().parent.parent.parent)
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

import streamlit as st
import json
import pandas as pd
from get_a_noogler.io import parse_dict_input, generate_random_preferences
from get_a_noogler.core import get_strategy, list_available_strategies

def main():
    st.set_page_config(page_title="Get A Noogler - Matching Platform", page_icon="🚀", layout="wide")

    st.title("🚀 Get A Noogler: Multi-Algorithm Matching Platform")
    st.markdown("Allocate Nooglers to Teams using Stable Matching, Linear Sum, Squared Loss, or Minimax Optimization.")

    st.sidebar.header("Configuration")
    mode = st.sidebar.radio("Data Source", ["Demo Data", "Upload JSON Input", "Manual Interactive Entry"])

    preferences = None

    if mode == "Demo Data":
        num_n = st.sidebar.slider("Number of Nooglers", 4, 30, 10)
        num_t = st.sidebar.slider("Number of Teams", 2, 8, 3)
        preferences = generate_random_preferences(num_nooglers=num_n, num_teams=num_t)

    elif mode == "Upload JSON Input":
        sample_json_str = json.dumps({
            "nooglers": [
                {"id": "n1", "name": "Alice"},
                {"id": "n2", "name": "Bob"},
                {"id": "n3", "name": "Charlie"},
                {"id": "n4", "name": "David"},
                {"id": "n5", "name": "Eve"},
                {"id": "n6", "name": "Frank"}
            ],
            "teams": [
                {"id": "t1", "name": "Search Engine", "capacity": 2},
                {"id": "t2", "name": "Ads Core", "capacity": 2},
                {"id": "t3", "name": "DeepMind Infra", "capacity": 2}
            ],
            "noogler_preferences": {
                "n1": ["t1", "t3", "t2"],
                "n2": ["t2", "t1", "t3"],
                "n3": ["t1", "t2", "t3"],
                "n4": ["t3", "t1", "t2"],
                "n5": ["t2", "t3", "t1"],
                "n6": ["t3", "t2", "t1"]
            },
            "team_preferences": {
                "t1": ["n1", "n3", "n2", "n5", "n4", "n6"],
                "t2": ["n2", "n5", "n6", "n1", "n3", "n4"],
                "t3": ["n4", "n6", "n2", "n3", "n1", "n5"]
            }
        }, indent=2)

        st.sidebar.markdown("---")
        st.sidebar.download_button(
            label="📥 Download sample_input.json Template",
            data=sample_json_str,
            file_name="sample_input.json",
            mime="application/json",
            help="Download sample JSON file to see required structure and use as template."
        )

        uploaded_file = st.sidebar.file_uploader("Upload JSON Preference File", type=["json"])
        if uploaded_file is not None:
            data = json.load(uploaded_file)
            preferences = parse_dict_input(data)
        else:
            st.info("Please upload a valid JSON preference file to proceed. You can download the sample template from the sidebar.")
            st.subheader("💡 Sample JSON Template Structure")
            st.json(json.loads(sample_json_str))
            st.download_button(
                label="📥 Download sample_input.json",
                data=sample_json_str,
                file_name="sample_input.json",
                mime="application/json",
            )
            return

    elif mode == "Manual Interactive Entry":
        st.subheader("📝 Manual Data Entry Form")
        col1, col2 = st.columns(2)
        with col1:
            num_nooglers = st.number_input("Number of Nooglers (n)", min_value=2, max_value=50, value=4, step=1)
        with col2:
            num_teams = st.number_input("Number of Teams (m)", min_value=2, max_value=20, value=2, step=1)

        st.markdown("---")
        st.markdown("#### 1. Entity Names & Team Vacancies")
        
        noogler_cols = st.columns(min(int(num_nooglers), 4))
        noogler_names = []
        for i in range(int(num_nooglers)):
            col_idx = i % len(noogler_cols)
            with noogler_cols[col_idx]:
                name = st.text_input(f"Noogler #{i+1} Name", value=f"Noogler_{i+1}", key=f"n_name_{i}")
                noogler_names.append(name.strip())

        st.markdown("##### Teams & Vacancies")
        team_cols = st.columns(min(int(num_teams), 4))
        team_names = []
        team_capacities = []
        default_cap = max(1, int(num_nooglers) // int(num_teams))

        for j in range(int(num_teams)):
            col_idx = j % len(team_cols)
            with team_cols[col_idx]:
                t_name = st.text_input(f"Team #{j+1} Name", value=f"Team_{j+1}", key=f"t_name_{j}")
                if j == int(num_teams) - 1:
                    rem_cap = max(1, int(num_nooglers) - sum(team_capacities))
                    cap = st.number_input(f"{t_name} Capacity", min_value=1, max_value=int(num_nooglers), value=rem_cap, key=f"t_cap_{j}")
                else:
                    cap = st.number_input(f"{t_name} Capacity", min_value=1, max_value=int(num_nooglers), value=default_cap, key=f"t_cap_{j}")
                team_names.append(t_name.strip())
                team_capacities.append(int(cap))

        total_vacancies = sum(team_capacities)
        if total_vacancies != int(num_nooglers):
            st.error(f"⚠️ Mismatch: Total team vacancies ({total_vacancies}) must equal number of Nooglers ({num_nooglers}). Please adjust capacities.")
            return

        st.markdown("---")
        st.markdown("#### 2. Preference Rankings")

        nooglers_payload = [{"id": f"n_{i+1}", "name": noogler_names[i]} for i in range(len(noogler_names))]
        teams_payload = [{"id": f"t_{j+1}", "name": team_names[j], "capacity": team_capacities[j]} for j in range(len(team_names))]
        
        n_name_to_id = {noogler_names[i]: f"n_{i+1}" for i in range(len(noogler_names))}
        t_name_to_id = {team_names[j]: f"t_{j+1}" for j in range(len(team_names))}

        noogler_prefs_payload = {}
        team_prefs_payload = {}

        p_col1, p_col2 = st.columns(2)
        
        with p_col1:
            st.markdown("##### Noogler Preferences (Rank Teams from most to least preferred)")
            for i, n_name in enumerate(noogler_names):
                selected_teams = st.multiselect(
                    f"Preference order for {n_name}",
                    options=team_names,
                    default=team_names,
                    key=f"n_pref_select_{i}"
                )
                if len(selected_teams) != len(team_names):
                    st.warning(f"Please include all teams in preference list for {n_name}.")
                noogler_prefs_payload[f"n_{i+1}"] = [t_name_to_id[t] for t in selected_teams if t in t_name_to_id]

        with p_col2:
            st.markdown("##### Team Preferences (Rank Nooglers from most to least preferred)")
            for j, t_name in enumerate(team_names):
                selected_nooglers = st.multiselect(
                    f"Preference order for Team {t_name}",
                    options=noogler_names,
                    default=noogler_names,
                    key=f"t_pref_select_{j}"
                )
                if len(selected_nooglers) != len(noogler_names):
                    st.warning(f"Please include all Nooglers in preference list for Team {t_name}.")
                team_prefs_payload[f"t_{j+1}"] = [n_name_to_id[n] for n in selected_nooglers if n in n_name_to_id]

        manual_payload = {
            "nooglers": nooglers_payload,
            "teams": teams_payload,
            "noogler_preferences": noogler_prefs_payload,
            "team_preferences": team_prefs_payload
        }

        try:
            preferences = parse_dict_input(manual_payload)
        except Exception as e:
            st.error(f"Error constructing preferences: {e}")
            return

    if preferences is None:
        return

    val_report = preferences.validate()
    if not val_report.is_valid:
        st.error("Validation Failed for Input Preferences:")
        for err in val_report.errors:
            st.write(f"- {err}")
        return

    st.sidebar.markdown("---")
    st.sidebar.subheader("⚙️ Algorithm Selection")
    algo_labels = {
        "gale-shapley": "Gale-Shapley (Stable Matching)",
        "linear-sum": "Linear Ranking Minimisation (Global Sum)",
        "squared-loss": "Squared Ranking Loss (Egalitarian / Variance)",
        "minimax": "Minimax Matching (Bottleneck Optimisation)"
    }
    selected_algos = st.sidebar.multiselect(
        "Choose Algorithms to Run & Compare",
        options=list(algo_labels.keys()),
        format_func=lambda k: algo_labels[k],
        default=list(algo_labels.keys()),
    )

    if not selected_algos:
        st.warning("Please select at least one algorithm from the sidebar to view results.")
        return

    st.success(f"✅ Preference Matrix Validated: {len(preferences.nooglers)} Nooglers across {len(preferences.teams)} Teams.")

    # Render Input Setup Overview
    with st.expander("📋 View Input Setup & Mutual Preferences Overview", expanded=True):
        m_col1, m_col2, m_col3 = st.columns(3)
        m_col1.metric("Total Nooglers (n)", len(preferences.nooglers))
        m_col2.metric("Total Teams (m)", len(preferences.teams))
        m_col3.metric("Total Team Vacancies", sum(t.capacity for t in preferences.teams))

        noogler_map = {n.id: n.name for n in preferences.nooglers}
        team_map = {t.id: t.name for t in preferences.teams}

        st.markdown("##### 🏢 Team Vacancies & Team Manager Preferences")
        team_vacancies_rows = [
            {
                "Team Name": t.name,
                "Vacancies / Capacity": t.capacity,
                "Manager Preference Order Choice (Most > Least Preferred)": " > ".join([noogler_map[nid] for nid in preferences.team_preferences[t.id]])
            }
            for t in preferences.teams
        ]
        st.table(pd.DataFrame(team_vacancies_rows))

        st.markdown("##### 🎯 Noogler Preference Rankings")
        noogler_pref_rows = [
            {
                "Noogler Name": n.name,
                "Preference Order Choice (Most > Least Preferred)": " > ".join([team_map[tid] for tid in preferences.noogler_preferences[n.id]])
            }
            for n in preferences.nooglers
        ]
        st.table(pd.DataFrame(noogler_pref_rows))

    st.subheader("📊 Matching Results & Algorithm Comparisons")
    
    results = []
    for algo_name in selected_algos:
        strat = get_strategy(algo_name)
        res = strat.solve(preferences)
        results.append(res)

    # 1. Comparative Summary Table
    st.markdown("#### 🏆 Comparative Metrics Summary")
    summary_rows = []
    for r in results:
        m = r.metrics
        summary_rows.append({
            "Algorithm": r.algorithm_name,
            "Total Rank Sum": m.total_borda_score,
            "Stability Status": "100% Stable" if m.is_stable else f"{m.blocking_pairs_count} Blocking Pairs",
            "Mean Noogler Rank": m.mean_noogler_rank,
            "Mean Team Rank": m.mean_team_rank,
            "Worst Rank (Bottleneck)": m.bottleneck_rank,
        })
    st.table(pd.DataFrame(summary_rows))

    # 2. Detailed Assignments & Explanations Per Selected Algorithm
    st.markdown("---")
    st.markdown("#### 🎯 Detailed Assignments & Trade-off Explanations")
    
    tabs = st.tabs([r.algorithm_name for r in results])
    for idx, r in enumerate(results):
        with tabs[idx]:
            m = r.metrics
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Total Rank Sum", m.total_borda_score)
            c2.metric("Stability", "100% Stable" if m.is_stable else f"{m.blocking_pairs_count} Blocking Pairs")
            c3.metric("Mean Noogler Rank", f"{m.mean_noogler_rank:.2f}")
            c4.metric("Worst Rank (Bottleneck)", m.bottleneck_rank)

            st.markdown("##### 📌 Actual Team Assignments")
            assignment_rows = [
                {
                    "Noogler Name": a.noogler_name,
                    "Assigned Team": a.team_name,
                    "Noogler Preference Rank": a.noogler_rank,
                    "Team Preference Rank": a.team_rank,
                    "Combined Rank Sum": a.total_rank,
                }
                for a in r.assignments
            ]
            st.table(pd.DataFrame(assignment_rows))

            with st.expander(f"💡 Algorithm Reasoning & Explanation: {r.algorithm_name}"):
                st.markdown(r.explanation)

if __name__ == "__main__":
    main()
