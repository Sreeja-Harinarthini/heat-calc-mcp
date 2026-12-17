from heat_calc.formulas import heat_capacity_rate,ntu
from heat_calc.formulas import heat_capacity_rate, ntu, effectiveness_counterflow
from heat_calc.formulas import heat_capacity_rate, ntu, effectiveness_counterflow, heat_transfer,effectiveness
c_hot=heat_capacity_rate(0.5,4180)
c_cold=heat_capacity_rate(0.3,4180)
c_min=min(c_hot,c_cold)
print("C_hot:", c_hot)
print("C_cold:", c_cold)
print("C_min:",c_min)
print("NTU:", ntu(2000, c_min))
c_max = max(c_hot, c_cold)
cr = c_min / c_max
print("Cr:", cr)

eps = effectiveness_counterflow(c_min, 2000, cr)
print("eps:", round(eps, 3))
Heattransfer=heat_transfer(eps, c_min,60,20)
print("Heattransfer:",Heattransfer)
from heat_calc.formulas import min_ua_for_duty
print(min_ua_for_duty(80000,1, 4000, 2, 1000, 90, 30))

for a in ["counterflow","crossflow","parallel"]:
    print(a, round(effectiveness(2000,4000,0.5,a),3))
print(min_ua_for_duty(80000, 1, 4000, 2, 1000, 90, 30, "counterflow"))
print(min_ua_for_duty(80000, 1, 4000, 2, 1000, 90, 30, "crossflow"))
print(min_ua_for_duty(80000, 1, 4000, 2, 1000, 90, 30, "parallel"))