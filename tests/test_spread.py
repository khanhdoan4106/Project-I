import random

import networkx as nx
import pytest
from helpers import from_networkx

from sna.spread import average_spread, cascade, random_spread


def test_p_one_is_bfs_layers():
    h = nx.gnp_random_graph(40, 0.06, seed=3)
    g = from_networkx(h)
    rounds = cascade(g, [0], 1.0, random.Random(1))
    layers = [sorted(x) for x in nx.bfs_layers(h, [0])]
    assert [sorted(r) for r in rounds] == layers     # p = 1: dot i la nhung nguoi cach i buoc


def test_p_zero_only_seeds():
    g = from_networkx(nx.karate_club_graph())
    assert cascade(g, [3, 5], 0.0, random.Random(1)) == [[3, 5]]
    assert random_spread(g, 4, 0.0, runs=5) == 4


def test_each_person_informed_once():
    g = from_networkx(nx.karate_club_graph())
    rnd = random.Random(7)
    for _ in range(50):
        people = [u for r in cascade(g, [0, 33], 0.3, rnd) for u in r]
        assert len(people) == len(set(people))


def test_average_matches_theory():
    # duong thang a-b-c, bat dau tu a: ky vong 1 + p + p^2
    g = from_networkx(nx.path_graph(3))
    assert average_spread(g, [0], 0.5, runs=20000) == pytest.approx(1.75, abs=0.03)
    # tam giac: P(b biet tin) = p + (1-p)p^2 = 0,625
    t = from_networkx(nx.complete_graph(3))
    assert average_spread(t, [0], 0.5, runs=20000) == pytest.approx(2.25, abs=0.03)


def test_same_seed_same_result():
    g = from_networkx(nx.karate_club_graph())
    assert average_spread(g, [0], 0.2, 50, seed=1) == average_spread(g, [0], 0.2, 50, seed=1)
