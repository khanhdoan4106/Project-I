import random

import networkx as nx

from helpers import TINY
from sna.graph import Graph
from sna.io import load_graph
from sna.traversal import (bfs_distances, bfs_order, connected_components,
                           dfs_order, shortest_path)


def test_bfs_order():
    g = load_graph(TINY)
    ten = [g.name_of[u] for u in bfs_order(g, g.id_of["An"])]
    assert ten[0] == "An"
    assert set(ten) == {"An", "Binh", "Chi", "Dung", "Em"}   # khong co Gia, Hoa
    assert ten.index("Dung") < ten.index("Em")               # theo lop khoang cach


def test_bfs_distances():
    g = load_graph(TINY)
    d = bfs_distances(g, g.id_of["An"])
    assert d[g.id_of["Em"]] == 3
    assert d[g.id_of["Gia"]] == -1


def test_shortest_path():
    g = load_graph(TINY)
    i = g.id_of
    assert [g.name_of[u] for u in shortest_path(g, i["An"], i["Em"])] == ["An", "Chi", "Dung", "Em"]
    assert shortest_path(g, i["An"], i["Hoa"]) is None
    assert shortest_path(g, i["An"], i["An"]) == [i["An"]]


def test_dfs_same_vertices_as_bfs():
    g = load_graph(TINY)
    s = g.id_of["An"]
    assert set(dfs_order(g, s)) == set(bfs_order(g, s))   # thu tu khac, tap dinh giong


def test_connected_components():
    g = load_graph(TINY)
    i = g.id_of
    comp, k = connected_components(g)
    assert k == 2
    assert comp[i["Gia"]] == comp[i["Hoa"]] != comp[i["An"]]


def test_random_graph_matches_networkx():
    random.seed(1)
    g2, h = Graph(), nx.Graph()
    for _ in range(300):
        a, b = str(random.randrange(120)), str(random.randrange(120))
        g2.add_edge(a, b)
        h.add_nodes_from([a, b])
        if a != b:
            h.add_edge(a, b)

    _, k2 = connected_components(g2)
    assert g2.num_vertices() == h.number_of_nodes()
    assert g2.num_edges() == h.number_of_edges()
    assert k2 == nx.number_connected_components(h)

    expected = nx.single_source_shortest_path_length(h, "0")
    dist = bfs_distances(g2, g2.id_of["0"])
    assert all(dist[u] == expected.get(name, -1) for name, u in g2.id_of.items())
