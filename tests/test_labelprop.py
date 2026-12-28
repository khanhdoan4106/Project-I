import random
from collections import Counter

import networkx as nx
from helpers import from_networkx

from sna.labelprop import label_propagation


def test_two_separate_cliques():
    g = from_networkx(nx.disjoint_union(nx.complete_graph(5), nx.complete_graph(4)))
    label = label_propagation(g, random.Random(0))
    assert len(set(label[:5])) == len(set(label[5:])) == 1 and label[0] != label[5]


def test_everyone_follows_a_most_common_label():
    g = from_networkx(nx.karate_club_graph())
    for seed in range(5):
        label = label_propagation(g, random.Random(seed))
        for u in range(g.num_vertices()):
            count = Counter(label[v] for v in g.adj[u])
            assert count[label[u]] == max(count.values())
        assert label == label_propagation(g, random.Random(seed))      # cung hat giong thi cung ket qua


def test_isolated_vertex_keeps_its_label():
    assert label_propagation(from_networkx(nx.empty_graph(3)), random.Random(0)) == [0, 1, 2]
