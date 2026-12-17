import numpy as np


def get_demand(G):
    """Demand of every node as a numpy array (index = node id)."""
    return np.array([G.nodes[n]["demand"] for n in range(G.number_of_nodes())], dtype=float)


def weighted_avg_time(matrix, demand, locations):
    """Demand-weighted average time from each place to its nearest ambulance."""
    nearest = matrix[:, locations].min(axis=1)
    return float((nearest * demand).sum() / demand.sum())


def random_placement(n_nodes, k, seed=0):
    rng = np.random.default_rng(seed)
    return sorted(int(x) for x in rng.choice(n_nodes, size=k, replace=False))


def greedy_placement(matrix, demand, k):
    chosen = []
    for _ in range(k):
        best_node, best_cost = None, float("inf")
        for node in range(len(demand)):
            if node in chosen:
                continue
            cost = weighted_avg_time(matrix, demand, chosen + [node])
            if cost < best_cost:
                best_node, best_cost = node, cost
        chosen.append(best_node)
    return sorted(chosen)


def swap_improve(matrix, demand, start):
    current = list(start)
    current_cost = weighted_avg_time(matrix, demand, current)
    improved = True
    while improved:
        improved = False
        for i in range(len(current)):
            for node in range(len(demand)):
                if node in current:
                    continue
                candidate = current.copy()
                candidate[i] = node
                cost = weighted_avg_time(matrix, demand, candidate)
                if cost < current_cost - 1e-9:
                    current, current_cost = candidate, cost
                    improved = True
    return sorted(current)