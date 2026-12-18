import sys
sys.path.insert(0, "src")

import numpy as np

from ambulance.city import build_city, travel_time_matrix
from ambulance.emergencies import generate_emergencies
from ambulance.placement import (
    get_demand,
    greedy_placement,
    random_placement,
    swap_improve,
)
from ambulance.simulation import simulate

K = 8
RUNS = 30
DAYS = 30
RATES = [3, 5, 7, 9]   # roughly 21%, 35%, 50%, 64% busy

G = build_city()
matrix = travel_time_matrix(G)
demand = get_demand(G)
greedy = greedy_placement(matrix, demand, K)
optimized = swap_improve(matrix, demand, greedy)


def mean_se(values):
    """Mean and standard error (how much the mean itself wobbles)."""
    v = np.array(values)
    return v.mean(), v.std(ddof=1) / np.sqrt(len(v))


NAMES = ["Random", "Greedy", "Optimized", "Optimized+coverage"]

for rate in RATES:
    avg = {name: [] for name in NAMES}
    tail = {name: [] for name in NAMES}

    for run in range(RUNS):
        ems = generate_emergencies(G, rate_per_hour=rate, hours=24 * DAYS, seed=900 + run)
        sims = {
            "Random": simulate(matrix, random_placement(64, K, seed=run), ems),
            "Greedy": simulate(matrix, greedy, ems),
            "Optimized": simulate(matrix, optimized, ems),
            "Optimized+coverage": simulate(
                matrix, optimized, ems, policy="coverage", demand=demand, alpha=1
            ),
        }
        for name, res in sims.items():
            avg[name].append(np.mean(res.response_times))
            tail[name].append(np.percentile(res.response_times, 90))

    print(f"\n--- {rate} emergencies/hour ---")
    for name in NAMES:
        m, se = mean_se(avg[name])
        t, _ = mean_se(tail[name])
        print(f"{name:<20} avg {m:6.2f} +/- {se:4.2f} min   90th percentile {t:6.2f} min")

    for label, a, b in [
        ("Optimized - Greedy", "Optimized", "Greedy"),
        ("Coverage - Nearest", "Optimized+coverage", "Optimized"),
    ]:
        diff = np.array(avg[a]) - np.array(avg[b])
        m, se = mean_se(diff)
        print(f"{label}: {m:+.2f} +/- {se:.2f} min   (negative = first one is better)")