import random
from pathlib import Path

import networkx as nx
import pytest

from helpers import TINY, same_as_networkx, to_networkx
from sna.centrality import (
    approx_betweenness,
    approx_closeness,
    betweenness_centrality,
    closeness_centrality,
    degree_centrality,
)
from sna.compare import spearman
from sna.graph import Graph
from sna.io import load_graph
from sna.pagerank import pagerank

KARATE = Path(__file__).resolve().parent.parent / "data" / "karate.txt"


@pytest.fixture
def graphs():
    return [load_graph(TINY), load_graph(KARATE)]


def test_degree_centrality(graphs):
    g = graphs[0]
    assert degree_centrality(g)[g.id_of["Chi"]] == 0.5
    for g in graphs:
        assert same_as_networkx(g, degree_centrality(g), nx.degree_centrality(to_networkx(g)))


def test_closeness_centrality(graphs):
    g = graphs[0]
    cc = closeness_centrality(g)
    assert abs(cc[g.id_of["Chi"]] - 4 / 5 * 4 / 6) < 1e-12
    assert abs(cc[g.id_of["Gia"]] - 1 / 6) < 1e-12        # wf_improved phat thanh phan nho
    for g in graphs:
        assert same_as_networkx(g, closeness_centrality(g), nx.closeness_centrality(to_networkx(g)))


def test_betweenness_centrality(graphs):
    line = Graph()
    line.add_edge("a", "b")
    line.add_edge("b", "c")
    assert betweenness_centrality(line) == [0.0, 1.0, 0.0]
    for g in graphs:
        assert same_as_networkx(g, betweenness_centrality(g), nx.betweenness_centrality(to_networkx(g)))


def test_pagerank(graphs):
    lone = load_graph(TINY)
    lone.add_vertex("Khoa")                  # dinh co lap
    for g in graphs + [lone]:
        pr = pagerank(g)
        assert abs(sum(pr) - 1) < 1e-9
        assert same_as_networkx(g, pr, nx.pagerank(to_networkx(g)), tol=1e-6)


def test_karate_leaders_in_top3(graphs):
    gk = graphs[1]
    for values in [degree_centrality(gk), closeness_centrality(gk),
                   betweenness_centrality(gk), pagerank(gk)]:
        order = sorted(range(gk.num_vertices()), key=lambda u: values[u], reverse=True)
        assert {"0", "33"} <= {gk.name_of[u] for u in order[:3]}


def test_sampling_all_vertices_is_exact(graphs):
    for g in graphs:
        everyone = range(g.num_vertices())
        assert all(abs(a - b) < 1e-12 for a, b in zip(approx_closeness(g, everyone), closeness_centrality(g)))
        assert all(abs(a - b) < 1e-12 for a, b in zip(approx_betweenness(g, everyone), betweenness_centrality(g)))
        assert approx_betweenness(g, []) == approx_closeness(g, []) == [0.0] * g.num_vertices()


def test_sampling_is_unbiased_and_close(graphs):
    g = graphs[1]
    n = g.num_vertices()
    exact = betweenness_centrality(g)
    # trung binh cua n lan lay mau, moi lan mot dinh, dung bang ket qua chinh xac
    runs = [approx_betweenness(g, [s]) for s in range(n)]
    assert all(abs(sum(r[u] for r in runs) / n - exact[u]) < 1e-12 for u in range(n))
    rnd = random.Random(0)
    sample = rnd.sample(range(n), 17)
    assert spearman(approx_betweenness(g, sample), exact) > 0.8
    assert spearman(approx_closeness(g, sample), closeness_centrality(g)) > 0.8
