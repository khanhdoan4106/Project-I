import networkx as nx

from helpers import TINY, from_networkx
from sna.graph import Graph
from sna.io import load_graph, read_edges


def test_read_edges():
    edges = read_edges(TINY)
    assert len(edges) == 8                  # chua loc khuyen va canh trung
    assert edges[0] == ("An", "Binh")


def test_add_vertex():
    g = Graph()
    g.add_vertex("An")
    g.add_vertex("Binh")
    assert g.add_vertex("An") == 0          # them lan hai khong tao dinh moi
    assert g.name_of == ["An", "Binh"]


def test_add_edge_skips_loop_and_duplicate():
    g = Graph()
    g.add_edge("An", "Binh")
    g.add_edge("Binh", "An")    # trung
    g.add_edge("Em", "Em")      # khuyen
    assert g.adj == [{1}, {0}, set()]


def test_load_tiny():
    g = load_graph(TINY)
    n, m = g.num_vertices(), g.num_edges()
    assert (n, m) == (7, 6)
    assert sum(g.degree(u) for u in range(n)) == 2 * m
    assert g.degree(g.id_of["Chi"]) == 3


def test_karate_degree_matches_networkx():
    h = nx.karate_club_graph()
    g = from_networkx(h)
    assert g.num_vertices() == h.number_of_nodes()
    assert g.num_edges() == h.number_of_edges()
    for name, u in g.id_of.items():
        assert g.degree(u) == h.degree(name)
