"""MCP server exposing the heat_calc formulas as tools (stdio transport).

Never print() to stdout here: stdout carries the MCP protocol.
Use print(..., file=sys.stderr) for debugging; it shows up in the app's log.
"""

from mcp.server.mcpserver import MCPServer

from heat_calc import formulas

mcp = MCPServer("heat-calc")


@mcp.tool()
def c_to_k(c: float) -> float:
    """Convert a temperature from Celsius to Kelvin."""
    return formulas.c_to_k(c)


@mcp.tool()
def heat_capacity_rate(mass_flow: float, specific_heat: float) -> float:
    """Heat capacity rate C = m_dot * cp (W/K). mass_flow in kg/s, specific_heat in J/(kg*K)."""
    return formulas.heat_capacity_rate(mass_flow, specific_heat)


@mcp.tool()
def ntu(ua: float, c_min: float) -> float:
    """Number of transfer units NTU = UA / C_min. ua in W/K, c_min in W/K."""
    return formulas.ntu(ua, c_min)


@mcp.tool()
def effectiveness_counterflow(c_min: float, ua: float, cr: float) -> float:
    """Counterflow heat exchanger effectiveness (0 to 1). cr = C_min / C_max, between 0 and 1."""
    return formulas.effectiveness_counterflow(c_min, ua, cr)


@mcp.tool()
def heat_transfer(eps: float, c_min: float, t_hot_in: float, t_cold_in: float) -> float:
    """Heat transfer rate Q = eps * C_min * (T_hot_in - T_cold_in), in W."""
    return formulas.heat_transfer(eps, c_min, t_hot_in, t_cold_in)


if __name__ == "__main__":
    mcp.run()
