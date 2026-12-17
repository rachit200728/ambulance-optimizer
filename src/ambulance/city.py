import random

import networkx as nx
import numpy as np


def build_city(rows=8, cols=8, seed=42):
    """Build a grid city. Returns a networkx Graph."""
    rng = random.Random(seed)
    G = nx.Graph()

    # 1) Add nodes (places)
    for r in range(rows):
        for c in range(cols):
            node_id = r * cols + c
            G.add_node(
                node_id,
                pos=(c, rows - 1 - r),
                demand=rng.randint(1, 10),
            )

    # 2) Add edges (roads)
    for r in range(rows):
        for c in range(cols):
            node_id = r * cols + c
            if c + 1 < cols:
                G.add_edge(node_id, node_id + 1, time=round(rng.uniform(1, 5), 1))
            if r + 1 < rows:
                G.add_edge(node_id, node_id + cols, time=round(rng.uniform(1, 5), 1))

    return G


def travel_time_matrix(G):
    """Return an n x n matrix: matrix[i][j] = shortest travel time from i to j."""
    n = G.number_of_nodes()
    matrix = np.zeros((n, n))
    all_lengths = dict(nx.all_pairs_dijkstra_path_length(G, weight="time"))
    for i, distances in all_lengths.items():
        for j, d in distances.items():
            matrix[i][j] = d
    return matrix