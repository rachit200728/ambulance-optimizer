from dataclasses import dataclass, field

import numpy as np

from ambulance.placement import weighted_avg_time

@dataclass
class SimResult:
    response_times: list  # wait + travel, one value per emergency
    waits: list           # time spent waiting for any ambulance to be free
    events: list = field(default_factory=list)
    # each event: (emergency, ambulance_index, start, arrival, done)

def _pick_with_coverage(matrix, locations, free, node, demand, alpha):
    """Choose among free ambulances using travel time + coverage penalty."""
    base_cost = weighted_avg_time(matrix, demand, [locations[i] for i in free])
    best, best_score = None, float("inf")
    for i in free:
        rest = [locations[j] for j in free if j != i]
        coverage_loss = weighted_avg_time(matrix, demand, rest) - base_cost
        score = matrix[locations[i]][node] + alpha * coverage_loss
        if score < best_score:
            best, best_score = i, score
    return best

def simulate(matrix, locations, emergencies, policy="nearest", demand=None, alpha=1.0):
    """Nearest-free-ambulance dispatch. Emergencies must be sorted by time."""
    n_amb = len(locations)
    free_at = [0.0] * n_amb
    response_times = []
    waits = []
    events = []

    for e in emergencies:
        free = [i for i in range(n_amb) if free_at[i] <= e.time]

        if free:
            if policy == "coverage" and len(free) > 1:
                amb = _pick_with_coverage(matrix, locations, free, e.node, demand, alpha)
            else:
                amb = min(free, key=lambda i: matrix[locations[i]][e.node])
        else:
            amb = min(range(n_amb), key=lambda i: free_at[i]+ matrix[locations[i]][e.node])

        start = max(free_at[amb], e.time)
        wait = start - e.time
        travel = matrix[locations[amb]][e.node]

        response_times.append(wait + travel)
        waits.append(wait)
        free_at[amb] = start + travel + e.service_time
        events.append((e, amb, start, start + travel, free_at[amb]))

    return SimResult(response_times, waits, events)


def summarize(result, threshold=8):
    """Turn raw results into a few easy-to-read numbers."""
    rt = np.array(result.response_times)
    waits = np.array(result.waits)
    return {
        "avg_response": float(rt.mean()),
        "pct_within": float(100 * (rt <= threshold).mean()),
        "avg_wait": float(waits.mean()),
        "pct_delayed": float(100 * (waits > 0).mean()),
    }