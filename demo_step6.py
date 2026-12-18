import os
import sys
sys.path.insert(0, "src")

import matplotlib.pyplot as plt

from ambulance.city import build_city, travel_time_matrix
from ambulance.emergencies import generate_emergencies
from ambulance.placement import get_demand, greedy_placement, swap_improve
from ambulance.simulation import simulate
from ambulance.visualize import animate_day

K = 8
G = build_city()
matrix = travel_time_matrix(G)
demand = get_demand(G)

greedy = greedy_placement(matrix, demand, K)
optimized = swap_improve(matrix, demand, greedy)

ems = generate_emergencies(G, rate_per_hour=10, hours=24, seed=7)
result = simulate(matrix, optimized, ems)

anim = animate_day(G, optimized, result.events, start_min=0, end_min=360, step=3)

os.makedirs("docs", exist_ok=True)
anim.save("docs/demo.gif", writer="pillow", fps=12)
print("Saved docs/demo.gif")

plt.show()