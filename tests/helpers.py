"""Hàm hỗ trợ cho test."""

from pathlib import Path

from sna.graph import Graph

TINY = Path(__file__).parent / "data" / "tiny.txt"


def from_networkx(g):
    """Chuyển đồ thị NetworkX sang Graph của mình (chỉ dùng để đối chiếu trong test)."""
    graph = Graph()
    for u in g.nodes():
        graph.add_vertex(u)
    for u, v in g.edges():
        graph.add_edge(u, v)
    return graph


def to_networkx(g):
    """Dựng đồ thị NetworkX tương ứng với Graph của mình (chỉ để đối chiếu)."""
    import networkx as nx

    h = nx.Graph()
    h.add_nodes_from(g.name_of)
    for u in range(g.num_vertices()):
        for v in g.adj[u]:
            h.add_edge(g.name_of[u], g.name_of[v])
    return h


def same_as_networkx(g, mine, theirs, tol=1e-9):
    """So kết quả theo chỉ số đỉnh của mình với dict theo tên của NetworkX."""
    return all(abs(mine[u] - theirs[g.name_of[u]]) <= tol for u in range(g.num_vertices()))
