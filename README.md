# 🚀 Get A Noogler: Multi-Algorithm Matching & Allocation Platform

`get_a_noogler` is a modular, multi-algorithm allocation engine designed for Super Managers to assign $n$ Nooglers to $m$ teams (each led by a team manager with a fixed capacity $x_1, x_2, \dots, x_m$ where $\sum x_i = n$) based on discrete preference lists.

---

## 🌟 Key Features & Optimization Algorithms

### 1. Four Mathematical Allocation Strategies
* **Gale-Shapley (Many-to-One Deferred Acceptance)**: Guarantees 100% stable matching with zero blocking pairs. Supports both Noogler-Proposing (Noogler-optimal) and Team-Proposing (Team-optimal) variants.
* **Linear Ranking Minimisation (Global Social Welfare)**: Solves Minimum Weight Bipartite Matching to minimize total sum of participant ranks across the organization.
* **Squared Ranking Loss (Egalitarian / Variance-Minimising)**: Penalizes bad individual ranks quadratically ($[R_P]^2 + [R_T]^2$) to eliminate extreme discontent and achieve balanced satisfaction.
* **Minimax Matching (Bottleneck Assignment)**: Solves bottleneck bipartite matching (using binary search + Hopcroft-Karp) to minimize the worst-case rank assigned to any single individual or team.

### 2. Three Modular Data Ingestion Modes
* **Demo Data Mode**: Auto-generates synthetic datasets with **randomly partitioned non-equal team capacities** for quick testing and benchmarking.
* **JSON File Input Mode**: Ingests structured JSON datasets (`sample_input.json`).
* **Manual Interactive Entry Mode**: Prompts users step-by-step for entity names, capacities, and preferences via CLI terminal or Streamlit forms (processed strictly in-memory without writing temporary files).

### 3. Comprehensive Output & Reporting
Across all interfaces and ingestion modes, `get_a_noogler` provides:
* **Input Setup & Mutual Preferences Overview**: Displays $n$, $m$, team vacancies, and preference lists using ` > ` separators (e.g. `Team 1 > Team 2 > Team 3`).
* **Actual Team Assignment Tables**: Displays exact matches (`Noogler Name`, `Assigned Team`, `Noogler Rank`, `Team Rank`, `Combined Rank Sum`).
* **Comparative Summary Metrics**: Side-by-side comparison of Borda Rank Sum, Stability Status (blocking pair detection), Mean Ranks, and Worst-Case Bottleneck Rank.
* **Natural Language Reasoning & Explanations**: Automated trade-off analysis explaining why a matching was produced and its mathematical properties.
* **Algorithm Filtering**: Select and compare any subset of algorithms (`--algorithms` in CLI, multiselect in GUI).

---

## 🛠️ Quick Start & Setup

Assuming `python3` exists on your system (even if global `pip` is not installed or available in PATH):

```bash
# 1. Navigate to project directory
cd get_a_noogler

# 2. Create a virtual environment named 'venv' using python3 module
python3 -m venv venv

# 3. Activate the virtual environment (makes 'pip' available)
source venv/bin/activate

# 4. Install dependencies inside the active virtual environment
pip install -r requirements.txt
# or install in editable mode:
pip install -e .
```

### Zero-Dependency Fallback Mode (No Package Installation Required)
If you do not wish to install third-party packages, `get_a_noogler` can run immediately using pure Python 3 standard library:
```bash
PYTHONPATH=src python3 src/get_a_noogler/cli/main.py compare --demo
```

---

## 📖 How to Run the Project

### 1. Command Line Interface (CLI)

#### **Mode A: Synthetic Demo Data**
Runs multi-algorithm comparison on auto-generated demo data:
```bash
PYTHONPATH=src python3 src/get_a_noogler/cli/main.py compare --demo
```

#### **Mode B: Custom JSON File Input**
Runs a specific algorithm or compares algorithms using an input file:
```bash
# Run specific algorithm (e.g. gale-shapley, linear-sum, squared-loss, minimax)
PYTHONPATH=src python3 src/get_a_noogler/cli/main.py run --input sample_input.json --algorithm gale-shapley

# Compare all algorithms on JSON input
PYTHONPATH=src python3 src/get_a_noogler/cli/main.py compare --input sample_input.json

# Filter specific algorithms to compare
PYTHONPATH=src python3 src/get_a_noogler/cli/main.py compare --input sample_input.json --algorithms gale-shapley,linear-sum
```

#### **Mode C: Manual Interactive Entry**
Interactively enter Nooglers, Teams, capacities, and preference rankings step-by-step in the terminal:
```bash
# Interactive sub-command for single algorithm
PYTHONPATH=src python3 src/get_a_noogler/cli/main.py interactive --algorithm gale-shapley

# Interactive sub-command with multi-algorithm comparison
PYTHONPATH=src python3 src/get_a_noogler/cli/main.py interactive --compare

# Using the --manual (-m) flag on run or compare commands
PYTHONPATH=src python3 src/get_a_noogler/cli/main.py run --manual --algorithm gale-shapley
PYTHONPATH=src python3 src/get_a_noogler/cli/main.py compare --manual
```

#### **Mode D: List Algorithms**
Lists all available matching strategies and descriptions:
```bash
PYTHONPATH=src python3 src/get_a_noogler/cli/main.py list
```

---

### 2. Streamlit Web GUI

Launch the interactive Streamlit web application:
```bash
streamlit run src/get_a_noogler/gui/app.py
# or using venv python:
./venv/bin/streamlit run src/get_a_noogler/gui/app.py
```

Within the Streamlit sidebar, select from 3 Data Sources:
1. **Demo Data**: Adjust sliders for Nooglers ($n$) and Teams ($m$). Generates random preference matrices with non-equal capacities.
2. **Upload JSON Input**: 
   * Drag-and-drop a `.json` preference file.
   * Includes a **📥 Download sample_input.json Template** button and interactive JSON schema structure preview (`st.json`).
3. **Manual Interactive Entry**: Fill out dynamic forms for Noogler names, Team names/vacancies, and rank preferences using ordered multiselect widgets.

**Features in Web App**:
* **📋 Input Setup & Mutual Preferences Overview**: Expander rendering metrics, Team Vacancies table, Noogler Preference Order table (`Team A > Team B`), and Team Manager Preference Order table (`Alice > Bob`).
* **⚙️ Algorithm Selection Sidebar Widget**: Multiselect to pick which algorithms to run and compare.
* **🏆 Comparative Summary Metrics Table**: Overall comparison of Total Rank Sum, Stability, Mean Ranks, and Bottleneck Rank.
* **🎯 Per-Algorithm Tabs**: Dedicated tabs showing metric cards, **📌 Actual Team Assignments Table (`st.table`)**, and expander reasoning explanations.

---

### 3. Model Context Protocol (MCP) Server

Start the FastMCP Tool Server for LLM Agent Integration (using active `venv` environment):
```bash
# Option A: After activating venv
source venv/bin/activate
PYTHONPATH=src python3 src/get_a_noogler/mcp/server.py

# Option B: Directly calling venv python
PYTHONPATH=src ./venv/bin/python3 src/get_a_noogler/mcp/server.py
```

The MCP Server equips LLMs with 5 tools mirroring the CLI and Web App capabilities:

#### 1. `allocate_nooglers`
* **Description**: Matches Nooglers to Teams based on preference lists and a specified matching strategy.
* **Parameters**:
  * `data` (dict): Dictionary with `nooglers`, `teams` (with capacities), `noogler_preferences`, and `team_preferences`.
  * `algorithm` (str, default `'gale-shapley'`): Choice of `'gale-shapley'`, `'linear-sum'`, `'squared-loss'`, or `'minimax'`.
* **Return Value**: Returns `valid` status, `input_summary`, exact `assignments` list (with `noogler_rank`, `team_rank`, `combined_rank`), evaluation `metrics`, and trade-off `explanation`.

#### 2. `compare_matching_algorithms`
* **Description**: Runs specified matching algorithms (or **ALL 4 algorithms by default**) side-by-side on the input dataset.
* **Parameters**:
  * `data` (dict): Preference dataset.
  * `algorithms` (list[str], optional): List of strategy keys to compare. Defaults to `['gale-shapley', 'linear-sum', 'squared-loss', 'minimax']`.
* **Return Value**: Returns `algorithms_compared` list and a `comparison` map containing metrics, assignment lists, and explanations for each algorithm.

#### 3. `validate_preference_data`
* **Description**: Validates input preference schema for completeness and checks capacity alignment ($\sum \text{capacities} = n$).
* **Parameters**:
  * `data` (dict): Preference dataset to check.
* **Return Value**: Returns `valid` boolean and structured `clarifying_questions` if missing data or capacity errors exist.

#### 4. `generate_demo_dataset`
* **Description**: Generates a synthetic benchmark dataset with randomly partitioned team capacities.
* **Parameters**:
  * `num_nooglers` (int, default `10`): Number of Nooglers.
  * `num_teams` (int, default `3`): Number of Teams.
  * `seed` (int, optional): Seed for reproducibility.
* **Return Value**: Returns valid dataset dictionary ready for matching or validation.

#### 5. `list_matching_algorithms`
* **Description**: Returns all available algorithm strategies and their mathematical property descriptions.
* **Parameters**: None.

---

## 🤖 Connecting MCP Server to LLMs (Claude, GPT, Gemini)

The MCP server exposes standard JSON-RPC tools over `stdio`, making it compatible with any MCP client or LLM environment.

### 1. Connecting to Claude (Claude Desktop & Claude Code)

Add the server configuration to your `claude_desktop_config.json` (located at `~/.config/Claude/claude_desktop_config.json` on Linux or `~/Library/Application Support/Claude/claude_desktop_config.json` on macOS):

```json
{
  "mcpServers": {
    "get_a_noogler": {
      "command": "/usr/local/google/home/tripathypratik/Documents/get_a_noogler/venv/bin/python3",
      "args": [
        "/usr/local/google/home/tripathypratik/Documents/get_a_noogler/src/get_a_noogler/mcp/server.py"
      ],
      "env": {
        "PYTHONPATH": "/usr/local/google/home/tripathypratik/Documents/get_a_noogler/src"
      }
    }
  }
}
```
*Once configured, open Claude Desktop and ask: "Allocate Alice, Bob, Charlie, and David to Search and Ads teams using Gale-Shapley."*

---

### 2. Connecting to Gemini (Gemini CLI / Antigravity / Google Agent Framework)

In Antigravity or Gemini MCP config files (e.g. `~/.gemini/config/mcp.json` or workspace `.agents/mcp.json`):

```json
{
  "mcpServers": {
    "get_a_noogler": {
      "command": "/usr/local/google/home/tripathypratik/Documents/get_a_noogler/venv/bin/python3",
      "args": [
        "/usr/local/google/home/tripathypratik/Documents/get_a_noogler/src/get_a_noogler/mcp/server.py"
      ],
      "env": {
        "PYTHONPATH": "/usr/local/google/home/tripathypratik/Documents/get_a_noogler/src"
      }
    }
  }
}
```

---

### 3. Connecting to GPT / OpenAI (ChatGPT Desktop / Custom GPT Agents)

For OpenAI Function Calling or MCP integrations (e.g., using `mcp` client SDK in Python):

```python
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Define MCP server connection pointing to active venv python
server_params = StdioServerParameters(
    command="/usr/local/google/home/tripathypratik/Documents/get_a_noogler/venv/bin/python3",
    args=["/usr/local/google/home/tripathypratik/Documents/get_a_noogler/src/get_a_noogler/mcp/server.py"],
    env={"PYTHONPATH": "/usr/local/google/home/tripathypratik/Documents/get_a_noogler/src"}
)

async def run_gpt_agent():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("Available Tools for GPT Agent:", [t.name for t in tools.tools])

            # Call matching tool
            result = await session.call_tool("allocate_nooglers", arguments={
                "data": payload,
                "algorithm": "gale-shapley"
            })
            print("Tool Response:", result.content)
```

---

## 📊 Sample Input JSON Schema (`sample_input.json`)

```json
{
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
}
```

---

## 🧪 Running Unit Tests

```bash
# Run pytest inside the virtual environment
./venv/bin/python3 -m pytest tests/test_all.py
```
