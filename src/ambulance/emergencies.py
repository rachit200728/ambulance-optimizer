from dataclasses import dataclass

import numpy as np


@dataclass
class Emergency:
    time: float          # minute at which the call arrives
    node: int            # place where it happens
    service_time: float  # minutes the ambulance stays busy with this call


def generate_emergencies(G, rate_per_hour=6, hours=24, seed=0):
    """Generate a time-sorted list of random emergencies."""
    rng = np.random.default_rng(seed)

    nodes = list(G.nodes)
    demand = np.array([G.nodes[n]["demand"] for n in nodes], dtype=float)
    probs = demand / demand.sum()

    total_minutes = hours * 60
    mean_gap = 60 / rate_per_hour

    emergencies = []
    t = rng.exponential(mean_gap)
    while t < total_minutes:
        node = int(rng.choice(nodes, p=probs))
        service = float(rng.uniform(20, 40))
        emergencies.append(Emergency(time=t, node=node, service_time=service))
        t += rng.exponential(mean_gap)

    return emergencies