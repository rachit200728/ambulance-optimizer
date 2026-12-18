from dataclasses import dataclass

import numpy as np


@dataclass
class SimResult:
    response_times: list  # wait + travel, one value per emergency
    waits: list           # time spent waiting for any ambulance to be free


def simulate(matrix, locations, emergencies):
    """Nearest-free-ambulance dispatch. Emergencies must be sorted by time."""
    n_amb = len(locations)
    free_at = [0.0] * n_amb
    response_times = []
    waits = []

    for e in emergencies:
        free = [i for i in range(n_amb) if free_at[i] <= e.time]

        if free:
            amb = min(free, key=lambda i: matrix[locations[i]][e.node])
        else:
            amb = min(range(n_amb), key=lambda i: free_at[i])

        start = max(free_at[amb], e.time)
        wait = start - e.time
        travel = matrix[locations[amb]][e.node]

        response_times.append(wait + travel)
        waits.append(wait)
        free_at[amb] = start + travel + e.service_time

    return SimResult(response_times, waits)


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