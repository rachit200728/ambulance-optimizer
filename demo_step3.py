import sys
sys.path.insert(0, "src")

import matplotlib.pyplot as plt
import networkx as nx

from ambulance.city import build_city
from ambulance.emergencies import generate_emergencies

G = build_city()
ems = generate_emergencies(G, rate_per_hour=6, hours=24, seed=0)

print("Emergencies in one day:", len(ems))
for e in ems[:5]:
    print(f"  minute {e.time:7.1f} | place {e.node:2d} | busy for {e.service_time:.0f} min")

# Simulate 60 days to see where emergencies concentrate
many = generate_emergencies(G, rate_per_hour=6, hours=24 * 60, seed=1)
counts = {n: 0 for n in G.nodes}
for e in many:
    counts[e.node] += 1

pos = nx.get_node_attributes(G, "pos")
sizes = [counts[n] * 1.5 for n in G.nodes]
nx.draw(G, pos, node_size=sizes, node_color="tomato", edge_color="gray", with_labels=True, font_size=7)
plt.title("Where emergencies actually happened (60 days)")
plt.show()