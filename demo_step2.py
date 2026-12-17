import sys
sys.path.insert(0, "src")

import matplotlib.pyplot as plt
import networkx as nx

from ambulance.city import build_city, travel_time_matrix

G = build_city()
matrix = travel_time_matrix(G)

print("Places:", G.number_of_nodes())
print("Roads:", G.number_of_edges())
print("Travel time from place 0 to place 63:", round(matrix[0][63], 1), "min")

pos = nx.get_node_attributes(G, "pos")
demand = nx.get_node_attributes(G, "demand")
sizes = [demand[n] * 60 for n in G.nodes]

nx.draw(G, pos, node_size=sizes, node_color="tomato", edge_color="gray", with_labels=True, font_size=7)
plt.title("City: bigger dot = more emergencies expected")
plt.show()