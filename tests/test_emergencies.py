import networkx as nx

from ambulance.city import build_city
from ambulance.emergencies import generate_emergencies


def test_emergencies_sorted_and_in_range():
    G = build_city()
    ems = generate_emergencies(G, hours=24, seed=1)
    times = [e.time for e in ems]
    assert times == sorted(times)
    assert all(0 <= t < 24 * 60 for t in times)
    assert all(e.node in G.nodes for e in ems)


def test_same_seed_gives_same_emergencies():
    G = build_city()
    a = generate_emergencies(G, seed=5)
    b = generate_emergencies(G, seed=5)
    assert a == b


def test_high_demand_node_gets_more_emergencies():
    G = nx.Graph()
    G.add_node(0, demand=1000)
    G.add_node(1, demand=1)
    G.add_edge(0, 1, time=1)
    ems = generate_emergencies(G, rate_per_hour=60, hours=100, seed=3)
    at_zero = sum(1 for e in ems if e.node == 0)
    assert at_zero > 0.9 * len(ems)