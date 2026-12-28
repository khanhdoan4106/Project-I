import random

import networkx as nx
import pytest
from helpers import from_networkx

from sna.robustness import largest_component_curve, robustness_index


def by_networkx(h, order):
    h = h.copy()
    sizes = [max(map(len, nx.connected_components(h)), default=0)]
    for u in order:
        h.remove_node(u)
        sizes.append(max(map(len, nx.connected_components(h)), default=0))
    return sizes


@pytest.mark.parametrize("seed", range(5))
def test_curve_matches_networkx(seed):
    h = nx.gnp_random_graph(40, 0.07, seed=seed)     # co ca dinh co lap
    order = list(range(40))
    random.Random(seed).shuffle(order)
    g = from_networkx(h)
    assert largest_component_curve(g, order) == by_networkx(h, order)
    assert largest_component_curve(g, order[:15]) == by_networkx(h, order[:15])   # chi xoa mot phan


def test_star_breaks_at_center():
    g = from_networkx(nx.star_graph(5))              # dinh 0 o giua, 5 canh
    assert largest_component_curve(g, [0]) == [6, 1]
    assert largest_component_curve(g, [1]) == [6, 5]
    assert largest_component_curve(g, []) == [6]


def test_robustness_index():
    g = from_networkx(nx.complete_graph(4))          # con lai 3, 2, 1, 0 nguoi
    assert robustness_index(largest_component_curve(g, [0, 1, 2, 3])) == pytest.approx(6 / 16)
