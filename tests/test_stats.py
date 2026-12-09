from helpers import TINY
from sna.io import load_graph
from sna.stats import summary, top_degree


def test_summary_tiny():
    g = load_graph(TINY)
    st = summary(g)
    assert st["largest_component"] == 5 and st["max_degree"] == 3
    assert st["components"] == 2
    assert top_degree(g, 1) == [("Chi", 3)]
