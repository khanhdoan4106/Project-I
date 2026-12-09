from pathlib import Path

import networkx as nx

from helpers import TINY, to_networkx
from sna.io import load_graph
from sna.louvain import aggregate, louvain, modularity, move_nodes, to_weighted
from sna.traversal import connected_components

DATA = Path(__file__).resolve().parent.parent / "data"


def karate():
    gk = load_graph(DATA / "karate.txt")
    labels = {}
    for line in (DATA / "karate_labels.txt").read_text(encoding="utf-8").splitlines():
        u, club = line.split(maxsplit=1)
        labels[u] = club
    return gk, labels


def as_sets(g, comm):
    groups = {}
    for u in range(g.num_vertices()):
        groups.setdefault(comm[u], set()).add(g.name_of[u])
    return list(groups.values())


def test_modularity_tiny():
    g = load_graph(TINY)
    comp, _ = connected_components(g)
    assert modularity(g, [0] * g.num_vertices()) == 0.0
    assert abs(modularity(g, comp) - (5 / 6 - (10 / 12) ** 2 + 1 / 6 - (2 / 12) ** 2)) < 1e-12


def test_modularity_matches_networkx():
    gk, labels = karate()
    truth = [0 if labels[gk.name_of[u]] == "Mr. Hi" else 1 for u in range(gk.num_vertices())]
    expected = nx.community.modularity(to_networkx(gk), as_sets(gk, truth))
    assert abs(modularity(gk, truth) - expected) < 1e-12


def test_move_nodes_and_aggregate():
    gk, _ = karate()
    wadj, loops = to_weighted(gk)
    comm, moved = move_nodes(wadj, loops)
    assert moved and len(set(comm)) < gk.num_vertices()
    assert modularity(gk, comm) > 0.3
    wadj2, loops2, _ = aggregate(wadj, loops, comm)
    assert len(wadj2) == len(set(comm))
    # tong trong so khong doi sau khi gop
    assert sum(sum(d.values()) for d in wadj2) / 2 + sum(loops2) == gk.num_edges()


def test_louvain_karate():
    gk, labels = karate()
    comm = louvain(gk)
    q = modularity(gk, comm)
    assert q >= 0.41
    assert abs(q - nx.community.modularity(to_networkx(gk), as_sets(gk, comm))) < 1e-12

    # purity: moi cong dong gan theo phe da so
    right = 0
    for c in set(comm):
        clubs = [labels[gk.name_of[u]] for u in range(gk.num_vertices()) if comm[u] == c]
        right += max(clubs.count(x) for x in set(clubs))
    assert right / gk.num_vertices() >= 0.9


def test_louvain_without_edges():
    g = load_graph(TINY)
    g2 = type(g)()
    for name in g.name_of:
        g2.add_vertex(name)
    assert louvain(g2) == list(range(g2.num_vertices()))   # moi dinh mot nhom
    assert modularity(g2, louvain(g2)) == 0.0
