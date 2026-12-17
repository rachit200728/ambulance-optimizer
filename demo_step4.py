import sys
sys.path.insert(0, "src")

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np

from ambulance.city import build_city, travel_time_matrix
from ambulance.placement import (
    get_demand,
    greedy_placement,
    random_placement,
    swap_improve,
    weighted_avg_time,
)

K = 8
G = build_city()
matrix = travel_time_matrix(G)
demand = get_demand(G)

random_costs = [
    weighted_avg_time(matrix, demand, random_placement(64, K, seed=s))
    for s in range(200)
]
greedy = greedy_placement(matrix, demand, K)
optimized = swap_improve(matrix, demand, greedy)

print(f"Random (average of 200 tries): {np.mean(random_costs):.2f} min")
print(f"Greedy:                        {weighted_avg_time(matrix, demand, greedy):.2f} min")
print(f"Optimized (swap search):       {weighted_avg_time(matrix, demand, optimized):.2f} min")
print("Greedy places:   ", greedy)
print("Optimized places:", optimized)

pos = nx.get_node_attributes(G, "pos")
one_random = random_placement(64, K, seed=0)

fig, axes = plt.subplots(1, 2, figsize=(13, 6))
for ax, locs, title in [
    (axes[0], one_random, "Random placement"),
    (axes[1], optimized, "Optimized placement"),
]:
    colors = ["royalblue" if n in locs else "lightgray" for n in G.nodes]
    sizes = [500 if n in locs else demand[n] * 40 for n in G.nodes]
    cost = weighted_avg_time(matrix, demand, locs)
    nx.draw(G, pos, ax=ax, node_color=colors, node_size=sizes, edge_color="lightgray", with_labels=True, font_size=7)
    ax.set_title(f"{title}: {cost:.1f} min avg")
plt.show()