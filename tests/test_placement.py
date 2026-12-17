import numpy as np

from ambulance.city import build_city, travel_time_matrix
from ambulance.placement import (
    get_demand,
    greedy_placement,
    random_placement,
    swap_improve,
    weighted_avg_time,
)


def test_weighted_avg_time_by_hand():
    matrix = np.array([[0, 1, 2], [1, 0, 1], [2, 1, 0]], dtype=float)
    demand = np.array([1, 1, 1], dtype=float)
    assert np.isclose(weighted_avg_time(matrix, demand, [1]), 2 / 3)


def test_placements_have_k_distinct_locations():
    G = build_city()
    matrix = travel_time_matrix(G)
    demand = get_demand(G)
    for locs in [
        random_placement(64, 8, seed=1),
        greedy_placement(matrix, demand, 8),
    ]:
        assert len(locs) == 8
        assert len(set(locs)) == 8


def test_strategies_get_better():
    G = build_city()
    matrix = travel_time_matrix(G)
    demand = get_demand(G)

    random_costs = [
        weighted_avg_time(matrix, demand, random_placement(64, 8, seed=s))
        for s in range(50)
    ]
    greedy = greedy_placement(matrix, demand, 8)
    greedy_cost = weighted_avg_time(matrix, demand, greedy)
    opt = swap_improve(matrix, demand, greedy)
    opt_cost = weighted_avg_time(matrix, demand, opt)

    assert greedy_cost < np.mean(random_costs)
    assert opt_cost <= greedy_cost + 1e-9