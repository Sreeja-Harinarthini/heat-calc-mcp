# heat-calc-mcp

A heat-exchanger calculator in Python, exposed to Claude through the Model Context Protocol (MCP). Ask a heat-exchanger question in plain English, and Claude picks the right tool, calls it with your numbers and reports the result.

## What it does

Two MCP tools, both based on the **ε-NTU (effectiveness – Number of Transfer Units) method**:

| Tool | Question it answers | Inputs | Output |
| --- | --- | --- | --- |
| `calculate_heat_transfer` (forward) | How much heat does this exchanger transfer? | Mass flow rates, specific heats, inlet temperatures, UA | Heat rate Q and outlet temperatures |
| `find_minimum_ua` (inverse) | What is the smallest exchanger that meets a target duty? | Target heat duty, mass flow rates, specific heats, inlet temperatures | Minimum UA (W/K) |

**UA** is the overall conductance: the overall heat transfer coefficient U times the area A, in W/K. A bigger UA means a bigger or better exchanger.

## How it works

1. **Capacity rates:** C = ṁ · cp for each stream; C_min and C_max are the smaller and larger, and Cr = C_min / C_max.
2. **NTU** = UA / C_min.
3. **Effectiveness ε** comes from the flow arrangement's formula (counterflow, parallel flow or crossflow).
4. **Heat rate:** Q = ε · C_min · (T_hot,in − T_cold,in). Outlet temperatures follow from an energy balance.

### Inverse design by bisection

Q increases monotonically with UA, so there is exactly one smallest UA that meets a target duty. `min_ua_for_duty` finds it by bisection:

- Rejects targets at or above Q_max = C_min · (T_hot,in − T_cold,in).
- Searches UA between 0 and 100,000 W/K, and raises a clear error if the chosen arrangement cannot reach the target within that range.
- Halves the interval until Q is within 1 W of the target (at most 100 iterations).

Bisection was chosen because it is guaranteed to converge for a monotonic function. Newton's method or Brent's method (`scipy.optimize.brentq`) would converge in fewer steps.

### Flow arrangements

`heat_calc/formulas.py` provides effectiveness for:

- **Counterflow:** the streams flow in opposite directions; most effective.
- **Crossflow:** both streams unmixed, using the common curve-fit approximation.
- **Parallel flow:** the streams flow the same way; effectiveness can never exceed 1 / (1 + Cr).

Choose one with the `arrangement` argument (default `"counterflow"`).

## Example

Hot water at 1 kg/s (cp 4000 J/kg·K) entering at 90 °C; air at 2 kg/s (cp 1000 J/kg·K) entering at 30 °C.

| Question | Result |
| --- | --- |
| Heat rate with UA = 4000 W/K, counterflow | ≈ 92,952 W |
| Minimum UA for 80 kW, counterflow | ≈ 2,773 W/K (exact value 2000 · 2 ln 2 = 2,772.6 W/K) |
| Minimum UA for 80 kW, crossflow | ≈ 3,048 W/K |
| Minimum UA for 80 kW, parallel flow | Not reachable: 80 kW is parallel flow's limit for an infinite exchanger, so the code raises an error |

## Project layout

```
heat-calc-mcp/
├── heat_calc/
│   ├── __init__.py
│   └── formulas.py      # ε-NTU formulas, arrangements, inverse design
├── server.py            # MCP server exposing the two tools
├── main.py              # runs the examples from the command line
└── requirements.txt
```

## Setup (Windows)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Run the examples:

```powershell
python main.py
```

### Connect to Claude Desktop

Add the server to Claude Desktop's `claude_desktop_config.json`, pointing at the virtual environment's Python and `server.py` (replace the paths with your own):

```json
{
  "mcpServers": {
    "heat-calc": {
      "command": "C:\\path\\to\\heat-calc-mcp\\.venv\\Scripts\\python.exe",
      "args": ["C:\\path\\to\\heat-calc-mcp\\server.py"]
    }
  }
}
```

Restart Claude Desktop, then ask, for example: *"What's the minimum UA to transfer 80 kW between these two streams?"*

## Limitations

- UA is an input; it is not calculated from geometry (tube size, fins, materials).
- Fluid properties are constant; no temperature dependence.
- No pressure drop, fouling or phase change (condensing or boiling).

## Next steps

- Expose the `arrangement` option through the MCP tools.
- Add pytest tests against known textbook cases.
- Calculate UA from exchanger geometry.
- Add pressure drop, and use Brent's method for the inverse search.
