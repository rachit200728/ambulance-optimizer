import networkx as nx
import numpy as np

from ambulance.city import build_city, travel_time_matrix


def test_city_size():
    G = build_city(rows=4, cols=5)
    assert G.number_of_nodes() == 20


def test_city_is_connected():
    G = build_city()
    assert nx.is_connected(G)


def test_travel_time_matrix():
    G = build_city(rows=3, cols=3)
    m = travel_time_matrix(G)
    assert m.shape == (9, 9)
    assert (m.diagonal() == 0).all()
    assert np.allclose(m, m.T)