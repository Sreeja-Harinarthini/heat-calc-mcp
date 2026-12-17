import math


def c_to_k(c: float) -> float:
    """Convert a temperature from Celsius to Kelvin."""
    return c + 273.15


def heat_capacity_rate(mass_flow, specific_heat):
    """How much heat a flowing fluid can carry per degree (W/K)."""
    if mass_flow <= 0:
        raise ValueError("mass_flow must be positive")
    if specific_heat <= 0:
        raise ValueError("specific_heat must be positive")
    return mass_flow * specific_heat


def ntu(ua, c_min):
    """Number of transfer units: exchanger size relative to the weaker fluid."""
    if ua <= 0:
        raise ValueError("ua must be positive")
    if c_min <= 0:
        raise ValueError("c_min must be positive")
    return ua / c_min


def effectiveness_counterflow(c_min, ua, cr):
    """Fraction of the maximum possible heat transferred (0 to 1)."""
    if not 0 <= cr <= 1:
        raise ValueError("cr must be between 0 and 1")
    n = ntu(ua, c_min)
    if cr == 1:
        return n / (1 + n)
    x = math.exp(-n * (1 - cr))
    eps = (1 - x) / (1 - cr * x)
    return eps
def effectiveness_parallel(c_min, ua, cr):
    """Parallel-flow effectiveness (0 to 1)."""
    n = ntu(ua, c_min)
    return (1 - math.exp(-n * (1 + cr))) / (1 + cr)


def effectiveness_crossflow(c_min, ua, cr):
    """Crossflow, both fluids unmixed (e.g. a car radiator). Standard approximation."""
    n = ntu(ua, c_min)
    if cr == 0:
        return 1 - math.exp(-n)
    return 1 - math.exp((n ** 0.22 / cr) * (math.exp(-cr * n ** 0.78) - 1))


def effectiveness(c_min, ua, cr, arrangement="counterflow"):
    """Pick the right effectiveness formula for the flow arrangement."""
    if arrangement == "counterflow":
        return effectiveness_counterflow(c_min, ua, cr)
    if arrangement == "parallel":
        return effectiveness_parallel(c_min, ua, cr)
    if arrangement == "crossflow":
        return effectiveness_crossflow(c_min, ua, cr)
    raise ValueError("arrangement must be counterflow, parallel or crossflow")

def heat_transfer(eps,c_min,t_hot_in,t_cold_in):
    if t_hot_in<t_cold_in:
        raise ValueError("thot must be greater than tcold")
    Q=eps*c_min*(t_hot_in-t_cold_in)
    return Q
def min_ua_for_duty(target_q, m_hot, cp_hot, m_cold, cp_cold, t_hot_in, t_cold_in, arrangement="counterflow"):
    """Find the smallest UA (W/K) that transfers target_q watts, using bisection."""
    # Part 1: fluid properties (they don't depend on UA)
    c_hot = heat_capacity_rate(m_hot, cp_hot)
    c_cold = heat_capacity_rate(m_cold, cp_cold)
    c_min = min(c_hot, c_cold)
    c_max = max(c_hot, c_cold)
    cr = c_min / c_max

    # Impossible-target check: even a huge exchanger can't beat q_max
    q_max = c_min * (t_hot_in - t_cold_in)
    if target_q <= 0 or target_q >= q_max:
        raise ValueError(f"target_q must be between 0 and {q_max:.0f} W")

    # Part 2: bisection search
    low = 0
    high = 100000
    q_high=heat_transfer(effectiveness(c_min, high, cr, arrangement), c_min, t_hot_in, t_cold_in)
    if q_high - target_q<1:
        raise ValueError(f"{arrangement} can deliver at most about {q_high:.0f} W")
    for i in range(100):
        mid = (low + high) / 2
        eps = effectiveness(c_min, mid, cr, arrangement)
        q = heat_transfer(eps, c_min, t_hot_in, t_cold_in)

        if abs(q - target_q) < 1:
            return mid
        if q < target_q:
            low = mid      # too small, so search the upper half
        else:
            high = mid     # too big, so search the lower half

    return mid
