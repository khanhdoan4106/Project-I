"""Thống kê tổng quan của đồ thị."""

from .traversal import connected_components


def summary(g):
    n, m = g.num_vertices(), g.num_edges()
    comp, k = connected_components(g)
    sizes = [0] * k
    for c in comp:
        sizes[c] += 1
    degs = [g.degree(u) for u in range(n)]
    return {
        "n": n,
        "m": m,
        "avg_degree": round(2 * m / n, 3) if n else 0,
        "max_degree": max(degs, default=0),
        "density": round(2 * m / (n * (n - 1)), 5) if n > 1 else 0,
        "components": k,
        "largest_component": max(sizes, default=0),
    }


def top_degree(g, k=5):
    order = sorted(range(g.num_vertices()), key=g.degree, reverse=True)
    return [(g.name_of[u], g.degree(u)) for u in order[:k]]
