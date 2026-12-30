"""Các thuật toán phỏng theo X, Pinterest, Facebook (follow, simclusters, distance, pixie)."""

import gzip
import random

import networkx as nx
import pytest
from helpers import from_networkx

from sna.distance import average_distance, reach_curve
from sna.follow import best, follow_adamic_adar, follower_counts, read_follows, salsa, visits, who_to_follow
from sna.linkpred import pixie_scores
from sna.pagerank import directed_pagerank
from sna.simclusters import interested_in, known_for, similar_people

# 0 theo doi 1, 2; ca 1 va 2 deu theo doi 3; chi 2 theo doi 4
SMALL = [[1, 2], [3], [3, 4], [], [0]]
KARATE = nx.karate_club_graph()


def test_read_follows(tmp_path):
    text = "# ghi chu\na b\na b\nb a\na a\nc a\n"
    plain, packed = tmp_path / "f.txt", tmp_path / "f.txt.gz"
    plain.write_text(text, encoding="utf-8")
    packed.write_bytes(gzip.compress(text.encode()))
    for path in (plain, packed):
        assert read_follows(path) == ([[1], [0], [0]], {"a": 0, "b": 1, "c": 2})


def test_directed_pagerank_matches_networkx():
    h = nx.gnp_random_graph(60, 0.05, seed=1, directed=True)
    rnd = random.Random(0)
    for u, v in h.edges:
        h[u][v]["weight"] = rnd.randint(1, 9)
    follows = [list(h[u]) for u in range(60)]
    weight = [[h[u][v]["weight"] for v in h[u]] for u in range(60)]
    assert any(not row for row in follows)                    # co nguoi khong theo doi ai
    for mine, name in ((directed_pagerank(follows, tol=1e-12), None), (directed_pagerank(follows, weight, tol=1e-12), "weight")):
        theirs = nx.pagerank(h, weight=name, tol=1e-12, max_iter=500)
        assert mine == pytest.approx([theirs[u] for u in range(60)])


def test_directed_pagerank_no_convergence():
    with pytest.raises(RuntimeError):
        directed_pagerank(SMALL, tol=0, max_iter=3)


def test_follow_suggestions():
    assert follower_counts(SMALL) == [1, 1, 1, 2, 1]
    score = follow_adamic_adar(SMALL, 0)
    assert best(score, SMALL, 0, 10) == [3, 4] and best({0: 9, 1: 9, 3: 1}, SMALL, 0, 10) == [3]
    assert 3 in who_to_follow(SMALL, 0, random.Random(0))
    assert who_to_follow(SMALL, 3, random.Random(0)) == {}    # khong theo doi ai thi khong goi y duoc


def test_visits_close_to_personalized_pagerank():
    h = nx.gnp_random_graph(20, 0.2, seed=2, directed=True)
    count = visits([list(h[u]) for u in h], 0, random.Random(0), steps=200000)
    exact = nx.pagerank(h, personalization={0: 1}, dangling={0: 1})
    total, rest = sum(count.values()), 1 - exact[0]
    assert max(abs(count[v] / total - exact[v] / rest) for v in range(1, 20)) < 0.02


def test_salsa_by_hand():
    # vong 1: 3 nhan 1/2 tu nguoi 1 va 1/4 tu nguoi 2, 4 nhan 1/4; vong 2 chia nguoc lai roi chia tiep
    assert salsa(SMALL, {1: 1, 2: 1}, 1) == pytest.approx({3: 0.75, 4: 0.25})
    assert salsa(SMALL, {1: 1, 2: 1}, 2) == pytest.approx({3: 0.375 + 0.3125, 4: 0.3125})
    assert sum(salsa(SMALL, {1: 3, 2: 1}, 5).values()) == pytest.approx(1)


def test_pixie_prefers_shared_friends():
    g = from_networkx(KARATE)
    friends = [sorted(s) for s in g.adj]
    score = pixie_scores(friends, 15, random.Random(0))       # nguoi 15 chi quen 32 va 33
    first = best(score, friends, 15, 5)
    assert len(first) == 5 and all(g.adj[v] & g.adj[15] for v in first)
    assert pixie_scores([[], []], 0, random.Random(0)) == {}


def test_similar_people_is_cosine():
    follows = [[3, 4], [3, 4], [3], [], []]
    sim = similar_people(follows, 0.1, 2)
    assert sim[3] == pytest.approx({4: 2 / 6 ** 0.5}) and sim[4] == pytest.approx({3: 2 / 6 ** 0.5})
    assert similar_people(follows, 0.9, 2)[3] == {}           # duoi nguong thi bo
    assert similar_people(follows, 0.1, 3)[3] == {}           # nguoi 4 moi co 2 nguoi theo doi
    assert similar_people(follows, 0.1, 1, max_follows=1)[3] == {}


def test_simclusters_allows_overlap():
    # nguoi 0-3 theo doi nhom A (8, 9, 10), nguoi 4-7 theo doi nhom B (11, 12, 13), nguoi 14 theo doi ca hai
    a, b = [8, 9, 10], [11, 12, 13]
    follows = [a] * 4 + [b] * 4 + [[] for _ in range(6)] + [a + b]
    label = known_for(similar_people(follows, 0.3), random.Random(0))
    assert len({label[v] for v in a}) == len({label[v] for v in b}) == 1 and label[8] != label[11]
    assert label[0] is None
    joined = interested_in(follows, label)
    assert joined[0] == {label[8]} and joined[14] == {label[8], label[11]} and joined[8] == set()


def test_average_distance():
    assert average_distance([1, 3, 7]) == pytest.approx((1 * 2 + 2 * 4) / 6)
    h = nx.connected_watts_strogatz_graph(400, 6, 0.1, seed=3)
    curve = reach_curve(from_networkx(h), range(400), random.Random(0))
    assert len(curve) - 1 <= nx.diameter(h)
    assert average_distance(curve) == pytest.approx(nx.average_shortest_path_length(h), rel=0.12)
