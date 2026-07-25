from typing import Dict, Any, List

def prompt_cli_manual_entry() -> Dict[str, Any]:
    """
    Interactively prompts the user via CLI terminal to enter Nooglers, Teams, capacities,
    and mutual preference rankings with strict validation checks.
    Returns the dictionary payload in-memory (no file saved).
    """
    print("\n" + "=" * 60)
    print(" 📝 INTERACTIVE MANUAL DATA ENTRY MODE")
    print("=" * 60)

    # 1. Number of Nooglers
    while True:
        try:
            n_count_str = input("Enter number of Nooglers (people): ").strip()
            n_count = int(n_count_str)
            if n_count > 0:
                break
            print("❌ Number of Nooglers must be greater than 0.")
        except ValueError:
            print("❌ Invalid integer. Please try again.")

    # 2. Noogler names/IDs
    nooglers = []
    print(f"\nEnter names for {n_count} Nooglers (or press Enter for default):")
    for i in range(n_count):
        default_name = f"Noogler_{i+1}"
        name = input(f"  Noogler #{i+1} Name [{default_name}]: ").strip()
        if not name:
            name = default_name
        n_id = f"n_{i+1}"
        nooglers.append({"id": n_id, "name": name})

    noogler_id_map = {n["id"]: n["name"] for n in nooglers}
    noogler_name_map = {n["name"].lower(): n["id"] for n in nooglers}

    # 3. Teams & Capacities
    while True:
        while True:
            try:
                t_count_str = input("\nEnter number of Teams: ").strip()
                t_count = int(t_count_str)
                if t_count > 0:
                    break
                print("❌ Number of teams must be greater than 0.")
            except ValueError:
                print("❌ Invalid integer. Please try again.")

        teams = []
        total_capacity = 0
        print(f"\nEnter details for {t_count} Teams:")
        for j in range(t_count):
            default_t_name = f"Team_{j+1}"
            t_name = input(f"  Team #{j+1} Name [{default_t_name}]: ").strip()
            if not t_name:
                t_name = default_t_name
            
            while True:
                try:
                    cap_str = input(f"    Vacancies/Capacity for {t_name}: ").strip()
                    cap = int(cap_str)
                    if cap > 0:
                        break
                    print("❌ Team capacity must be at least 1.")
                except ValueError:
                    print("❌ Invalid integer for capacity.")

            t_id = f"t_{j+1}"
            teams.append({"id": t_id, "name": t_name, "capacity": cap})
            total_capacity += cap

        if total_capacity == n_count:
            break
        print(f"\n❌ Total team vacancies ({total_capacity}) does not match number of Nooglers ({n_count}). Please re-enter teams.")

    team_id_map = {t["id"]: t["name"] for t in teams}
    team_name_map = {t["name"].lower(): t["id"] for t in teams}

    # 4. Noogler Preferences
    print("\n" + "-" * 50)
    print(" 🎯 NOOGLER PREFERENCE RANKINGS")
    print(" Specify preference order of Teams for each Noogler.")
    print(" Available Teams: " + ", ".join([t["name"] for t in teams]))
    print("-" * 50)

    noogler_preferences: Dict[str, List[str]] = {}
    for n in nooglers:
        print(f"\nPreferences for {n['name']}:")
        for idx, t in enumerate(teams):
            print(f"  [{idx+1}] {t['name']}")

        while True:
            print("Enter space-separated numbers or team names in order of preference (most to least preferred):")
            input_line = input(f"  {n['name']} order: ").strip()
            tokens = input_line.split()

            selected_t_ids = []
            valid = True
            for tok in tokens:
                # Try index 1..m
                if tok.isdigit():
                    t_idx = int(tok) - 1
                    if 0 <= t_idx < len(teams):
                        t_id = teams[t_idx]["id"]
                        if t_id not in selected_t_ids:
                            selected_t_ids.append(t_id)
                        else:
                            print(f"❌ Duplicate team entry: '{teams[t_idx]['name']}'")
                            valid = False
                            break
                    else:
                        print(f"❌ Invalid index: {tok}")
                        valid = False
                        break
                else:
                    tok_lower = tok.lower()
                    if tok_lower in team_name_map:
                        t_id = team_name_map[tok_lower]
                        if t_id not in selected_t_ids:
                            selected_t_ids.append(t_id)
                        else:
                            print(f"❌ Duplicate team entry: '{tok}'")
                            valid = False
                            break
                    else:
                        print(f"❌ Unknown team name: '{tok}'")
                        valid = False
                        break

            if valid and len(selected_t_ids) == len(teams):
                noogler_preferences[n["id"]] = selected_t_ids
                break
            elif valid:
                print(f"❌ You must rank all {len(teams)} teams. Got {len(selected_t_ids)} teams.")

    # 5. Team Manager Preferences
    print("\n" + "-" * 50)
    print(" 🏢 TEAM MANAGER PREFERENCE RANKINGS")
    print(" Specify preference order of Nooglers for each Team Manager.")
    print(" Available Nooglers: " + ", ".join([n["name"] for n in nooglers]))
    print("-" * 50)

    team_preferences: Dict[str, List[str]] = {}
    for t in teams:
        print(f"\nPreferences for Team Manager of {t['name']}:")
        for idx, n in enumerate(nooglers):
            print(f"  [{idx+1}] {n['name']}")

        while True:
            print("Enter space-separated numbers or Noogler names in order of preference:")
            input_line = input(f"  {t['name']} manager order: ").strip()
            tokens = input_line.split()

            selected_n_ids = []
            valid = True
            for tok in tokens:
                if tok.isdigit():
                    n_idx = int(tok) - 1
                    if 0 <= n_idx < len(nooglers):
                        n_id = nooglers[n_idx]["id"]
                        if n_id not in selected_n_ids:
                            selected_n_ids.append(n_id)
                        else:
                            print(f"❌ Duplicate Noogler entry: '{nooglers[n_idx]['name']}'")
                            valid = False
                            break
                    else:
                        print(f"❌ Invalid index: {tok}")
                        valid = False
                        break
                else:
                    tok_lower = tok.lower()
                    if tok_lower in noogler_name_map:
                        n_id = noogler_name_map[tok_lower]
                        if n_id not in selected_n_ids:
                            selected_n_ids.append(n_id)
                        else:
                            print(f"❌ Duplicate Noogler entry: '{tok}'")
                            valid = False
                            break
                    else:
                        print(f"❌ Unknown Noogler name: '{tok}'")
                        valid = False
                        break

            if valid and len(selected_n_ids) == len(nooglers):
                team_preferences[t["id"]] = selected_n_ids
                break
            elif valid:
                print(f"❌ You must rank all {len(nooglers)} Nooglers. Got {len(selected_n_ids)} Nooglers.")

    print("\n✅ Manual entry successfully validated!")
    return {
        "nooglers": nooglers,
        "teams": teams,
        "noogler_preferences": noogler_preferences,
        "team_preferences": team_preferences,
    }
