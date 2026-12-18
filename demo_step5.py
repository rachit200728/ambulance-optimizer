import sys
sys.path.insert(0, "src")

import matplotlib.pyplot as plt
import numpy as np

from ambulance.city import build_city, travel_time_matrix
from ambulance.emergencies import generate_emergencies
from ambulance.placement import (
    get_demand,
    greedy_placement,
    random_placement,
    swap_improve,
)
from ambulance.simulation import simulate, summarize

K = 8        # ambulances
RUNS = 20    # how many different simulations to average
DAYS = 30    # length of each simulation
RATE = 10    # emergencies per hour

G = build_city()
matrix = travel_time_matrix(G)
demand = get_demand(G)

greedy = greedy_placement(matrix, demand, K)
optimized = swap_improve(matrix, demand, greedy)

names = ["Random", "Greedy", "Optimized"]
scores = {name: [] for name in names}

for run in range(RUNS):
    ems = generate_emergencies(G, rate_per_hour=RATE, hours=24 * DAYS, seed=100 + run)
    placements = {
        "Random": random_placement(64, K, seed=run),
        "Greedy": greedy,
        "Optimized": optimized,
    }
    for name, locs in placements.items():
        scores[name].append(summarize(simulate(matrix, locs, ems)))


def avg(name, key):
    return float(np.mean([s[key] for s in scores[name]]))


print(f"{'Strategy':<10}{'Avg response':>14}{'Within 8 min':>14}{'Avg wait':>10}{'Delayed':>9}")
for name in names:
    print(
        f"{name:<10}"
        f"{avg(name, 'avg_response'):>10.2f} min"
        f"{avg(name, 'pct_within'):>12.1f} %"
        f"{avg(name, 'avg_wait'):>7.2f} min"
        f"{avg(name, 'pct_delayed'):>7.1f} %"
    )

plt.bar(names, [avg(n, "avg_response") for n in names], color=["gray", "orange", "royalblue"])
plt.ylabel("Average response time (min)")
plt.title(f"Simulated {DAYS} days x {RUNS} runs, {RATE} emergencies/hour")
plt.show()