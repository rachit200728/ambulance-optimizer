import sys
sys.path.insert(0, "src")

import matplotlib.pyplot as plt
import numpy as np

from ambulance.city import build_city, travel_time_matrix
from ambulance.emergencies import generate_emergencies
from ambulance.placement import get_demand, greedy_placement, swap_improve
from ambulance.simulation import simulate, summarize

K = 8
RUNS = 20
DAYS = 30
RATES = [6, 10, 14]          # emergencies per hour (light, busy, very busy)
ALPHAS = [0, 0.5, 1, 2, 4]   # 0 = plain nearest-free

G = build_city()
matrix = travel_time_matrix(G)
demand = get_demand(G)
optimized = swap_improve(matrix, demand, greedy_placement(matrix, demand, K))

results = {rate: {a: [] for a in ALPHAS} for rate in RATES}

for rate in RATES:
    for run in range(RUNS):
        ems = generate_emergencies(G, rate_per_hour=rate, hours=24 * DAYS, seed=500 + run)
        for a in ALPHAS:
            if a == 0:
                res = simulate(matrix, optimized, ems)
            else:
                res = simulate(matrix, optimized, ems, policy="coverage", demand=demand, alpha=a)
            results[rate][a].append(summarize(res)["avg_response"])

print(f"{'alpha':<8}" + "".join(f"{'rate ' + str(r):>12}" for r in RATES))
for a in ALPHAS:
    label = "nearest" if a == 0 else str(a)
    print(f"{label:<8}" + "".join(f"{np.mean(results[r][a]):>9.2f} min" for r in RATES))

for rate in RATES:
    plt.plot(ALPHAS, [np.mean(results[rate][a]) for a in ALPHAS], marker="o", label=f"{rate}/hour")
plt.xlabel("alpha (0 = nearest free ambulance)")
plt.ylabel("Average response time (min)")
plt.title("Does coverage-aware dispatch beat nearest-free?")
plt.legend()
plt.show()