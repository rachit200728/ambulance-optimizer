import numpy as np

from ambulance.emergencies import Emergency
from ambulance.simulation import SimResult, simulate, summarize


def test_second_call_waits_when_only_ambulance_is_busy():
    matrix = np.array([[0, 5], [5, 0]], dtype=float)
    ems = [
        Emergency(time=0, node=1, service_time=10),
        Emergency(time=1, node=1, service_time=10),
    ]
    result = simulate(matrix, [0], ems)
    # 1st: travel 5, busy until 0 + 5 + 10 = 15
    # 2nd: arrives at 1, waits until 15 (14 min), then travels 5
    assert result.waits == [0, 14]
    assert result.response_times == [5, 19]


def test_second_ambulance_takes_over_when_first_is_busy():
    matrix = np.array([[0, 1, 2], [1, 0, 1], [2, 1, 0]], dtype=float)
    ems = [
        Emergency(time=0, node=0, service_time=10),
        Emergency(time=1, node=0, service_time=10),
    ]
    result = simulate(matrix, [0, 2], ems)
    # 1st: ambulance at node 0 is right there (0 min)
    # 2nd: that one is busy, so the ambulance at node 2 goes (2 min)
    assert result.response_times == [0, 2]


def test_summarize():
    result = SimResult(response_times=[2, 4, 10, 12], waits=[0, 0, 3, 5])
    s = summarize(result, threshold=8)
    assert s["avg_response"] == 7
    assert s["pct_within"] == 50
    assert s["pct_delayed"] == 50

def test_events_are_recorded():
    matrix = np.array([[0, 5], [5, 0]], dtype=float)
    ems = [
        Emergency(time=0, node=1, service_time=10),
        Emergency(time=1, node=1, service_time=10),
    ]
    result = simulate(matrix, [0], ems)
    _, amb, start, arrival, done = result.events[0]
    assert (amb, start, arrival, done) == (0, 0, 5, 15)
    _, amb, start, arrival, done = result.events[1]
    assert (amb, start, arrival, done) == (0, 15, 20, 30)


def test_coverage_policy_with_zero_alpha_matches_nearest():
    from ambulance.city import build_city, travel_time_matrix
    from ambulance.emergencies import generate_emergencies
    from ambulance.placement import get_demand

    G = build_city()
    matrix = travel_time_matrix(G)
    demand = get_demand(G)
    locs = [7, 17, 19, 22, 33, 45, 50, 62]
    ems = generate_emergencies(G, rate_per_hour=15, hours=48, seed=2)

    a = simulate(matrix, locs, ems, policy="nearest")
    b = simulate(matrix, locs, ems, policy="coverage", demand=demand, alpha=0)
    assert a.response_times == b.response_times