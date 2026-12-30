import random
from pathlib import Path

import pytest
from scipy.stats import spearmanr

from sna.centrality import degree_centrality
from sna.compare import as_groups, group_match, overlap, rank_of, ranking, ranks, spearman, top_k
from sna.io import load_graph
from sna.pagerank import pagerank

KARATE = Path(__file__).resolve().parent.parent / "data" / "karate.txt"


def test_ranking_and_top_k():
    v = [0.1, 0.5, 0.5, 0.9]
    assert ranking(v) == [3, 1, 2, 0]          # bang nhau thi chi so nho truoc
    assert top_k(v, 2) == {3, 1}
    assert rank_of(v, 0) == 4


def test_overlap():
    a = [4, 3, 2, 1]
    b = [4, 1, 2, 3]
    assert overlap(a, a, 2) == 1.0
    assert overlap(a, b, 2) == 0.5             # top 2: {0,1} va {0,3}


def test_ranks_with_ties():
    assert ranks([10, 20, 20, 30]) == [1.0, 2.5, 2.5, 4.0]


def test_spearman_matches_scipy():
    rnd = random.Random(4)
    for _ in range(5):
        a = [rnd.randint(0, 9) for _ in range(40)]   # nhieu gia tri bang nhau
        b = [x + rnd.random() * 5 for x in a]
        assert abs(spearman(a, b) - spearmanr(a, b).statistic) < 1e-12
    assert abs(spearman([1, 2, 3], [3, 2, 1]) + 1) < 1e-12


def test_spearman_constant():
    assert spearman([1, 1, 1], [2, 2, 2]) == 1.0      # deu dong hang: hai bang giong het
    assert spearman([1, 1, 1], [1, 2, 3]) == 0.0


def test_karate_degree_vs_pagerank():
    g = load_graph(KARATE)
    deg, pr = degree_centrality(g), pagerank(g)
    assert overlap(deg, pr, 5) == 1.0          # cung top 5
    assert spearman(deg, pr) > 0.8


def test_group_match():
    real = [{0, 1, 2}, {3, 4, 5}]
    assert group_match(set(map(frozenset, real)), as_groups([7, 7, 7, 2, 2, 2])) == {"f1_there": 1, "f1_back": 1, "f1": 1}
    # gop het lam mot nhom: moi chieu duoc 2 * 3 / (3 + 6)
    assert group_match(real, [range(6)])["f1"] == pytest.approx(2 / 3)
    # nhom that thu hai khong ai tim ra tinh 0; nhom toan nguoi khong co nhan va nhom duoi 3 nguoi thi bo qua
    assert group_match(real, [{0, 1, 2}, {6, 7, 8}, {3, 4}]) == {"f1_there": 0.5, "f1_back": 1, "f1": 0.75}
