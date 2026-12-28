import random

import networkx as nx
import pytest
from helpers import from_networkx

from sna.linkpred import (
    adamic_adar,
    auc,
    common_neighbors,
    hide_edges,
    jaccard,
    sample_non_edges,
    strangers,
    suggest,
    suggest_walk,
    top_pairs,
    walk_scores,
)

H = nx.karate_club_graph()
G = from_networkx(H)


def test_scores_match_networkx():
    pairs = list(nx.non_edges(H))
    for mine, theirs in [(jaccard, nx.jaccard_coefficient), (adamic_adar, nx.adamic_adar_index)]:
        for u, v, x in theirs(H, pairs):
            assert mine(G, u, v) == pytest.approx(x)
    for u, v in pairs:
        assert common_neighbors(G, u, v) == len(list(nx.common_neighbors(H, u, v)))


def test_jaccard_isolated():
    g = from_networkx(nx.empty_graph(2))
    assert jaccard(g, 0, 1) == 0.0


def test_strangers_are_at_distance_two():
    for u in H:
        dist = nx.single_source_shortest_path_length(H, u)
        assert strangers(G, u) == {v for v, d in dist.items() if d == 2}


def test_suggest_and_top_pairs():
    expected = sorted(((u, v, common_neighbors(G, u, v)) for u, v in nx.non_edges(H)),
                      key=lambda x: (-x[2], x[0], x[1]))
    expected = [(min(u, v), max(u, v), x) for u, v, x in expected]
    assert top_pairs(G, common_neighbors, 10) == expected[:10]
    got = suggest(G, 0, common_neighbors, 5)
    assert len(got) == 5 and all(v not in G.adj[0] and v != 0 for v, _ in got)
    assert [x for _, x in got] == sorted((x for _, x in got), reverse=True)


def test_hide_edges():
    rest, hidden = hide_edges(G, 0.1, random.Random(1))
    assert len(hidden) == 8 and rest.num_edges() == 70
    assert rest.name_of == G.name_of                 # chi so dinh giu nguyen
    assert all(v in G.adj[u] and v not in rest.adj[u] for u, v in hidden)


def test_sample_non_edges():
    pairs = sample_non_edges(G, 30, random.Random(1))
    assert len(pairs) == 30 and all(u < v and v not in G.adj[u] for u, v in pairs)
    with pytest.raises(ValueError):
        sample_non_edges(from_networkx(nx.complete_graph(4)), 1, random.Random(1))


def test_auc_matches_brute_force():
    rnd = random.Random(5)
    pos = [rnd.randint(2, 9) for _ in range(40)]
    neg = [rnd.randint(0, 7) for _ in range(60)]
    brute = sum((a > b) + 0.5 * (a == b) for a in pos for b in neg) / (len(pos) * len(neg))
    assert auc(pos, neg) == pytest.approx(brute)
    assert auc([1, 1], [1, 1]) == 0.5 and auc([2], [1]) == 1.0


def test_walk_matches_matrix_powers():
    p = 0.85 * nx.to_numpy_array(H, weight=None)
    p /= p.sum(axis=1, keepdims=True) / 0.85
    visits = p + p @ p + p @ p @ p
    for u in H:
        score = walk_scores(G, u)
        assert [score.get(v, 0.0) for v in H] == pytest.approx(list(visits[u]))


def test_walk_reaches_people_without_common_friends():
    g = from_networkx(nx.path_graph(5))
    assert [v for v, _ in suggest(g, 0, common_neighbors)] == [2]
    assert [v for v, _ in suggest_walk(g, 0)] == [2, 3]
    assert suggest_walk(from_networkx(nx.empty_graph(2)), 0) == []
