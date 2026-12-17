from mcp.server.mcpserver import MCPServer
from heat_calc.formulas import heat_capacity_rate, ntu, effectiveness_counterflow, heat_transfer, min_ua_for_duty

mcp=MCPServer("heat-calc")

@mcp.tool()
def calculate_heat_transfer(
    hot_mass_flow: float,
    cold_mass_flow: float,
    hot_specific_heat: float,
    cold_specific_heat: float,
    hot_inlet_temp: float,
    cold_inlet_temp: float,
    ua: float,
)-> dict:
    """Caluclate heat transferred in a counterflow heat exchanger(eplsilon NTU-method).
    Units: mass flow in kg/s, specific heat in j/kg-K, temperatures in C, UA in W/K.
    returns heat transfer, effectiveness, NTU and both outlet temperatures"""
    c_hot=heat_capacity_rate(hot_mass_flow, hot_specific_heat)
    c_cold=heat_capacity_rate(cold_mass_flow,cold_specific_heat)
    c_min=min(c_hot,c_cold)
    c_max=max(c_hot,c_cold)

    eps=effectiveness_counterflow(c_min, ua, c_min/c_max)
    q=heat_transfer(eps, c_min,hot_inlet_temp,cold_inlet_temp)

    return{
        "heat_transfer_W":round(q,1),
        "effectiveness":round(eps,3),
        "ntu":round(ntu(ua,c_min),3),
        "hot_outlet_temp_C":round(hot_inlet_temp-q/c_hot,1),
        "cold_outlet_temp_C":round(cold_inlet_temp+q/c_cold,1),
    
    }
@mcp.tool()
def find_minimum_ua(
    target_heat_W: float,
    hot_mass_flow: float,
    hot_specific_heat: float,
    cold_mass_flow: float,
    cold_specific_heat: float,
    hot_inlet_temp: float,
    cold_inlet_temp: float,
) -> dict:
    """Inverse design: find the smallest UA (W/K) for a counterflow heat exchanger
    that transfers target_heat_W. Units: mass flow in kg/s, specific heat in J/kg-K,
    temperatures in C, heat in W. Errors if the target exceeds the maximum possible heat."""
    ua = min_ua_for_duty(
        target_heat_W,
        hot_mass_flow, hot_specific_heat,
        cold_mass_flow, cold_specific_heat,
        hot_inlet_temp, cold_inlet_temp,
    )
    return {
        "required_ua_W_per_K": round(ua, 1),
        "target_heat_W": target_heat_W,
    }

if __name__=="__main__":
    mcp.run()