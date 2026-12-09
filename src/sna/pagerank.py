"""PageRank bằng lặp luỹ thừa."""


def pagerank(g, alpha=0.85, tol=1e-6, max_iter=100):
    n = g.num_vertices()
    if n == 0:
        return []
    x = [1 / n] * n
    for _ in range(max_iter):
        new = [0.0] * n
        dangling = 0.0
        for u in range(n):
            if g.degree(u) == 0:
                dangling += x[u]             # dinh co lap: chia deu cho ca mang
                continue
            share = alpha * x[u] / g.degree(u)
            for v in g.adj[u]:
                new[v] += share
        base = (1 - alpha) / n + alpha * dangling / n
        new = [p + base for p in new]
        err = sum(abs(new[u] - x[u]) for u in range(n))
        x = new
        if err < n * tol:                    # tieu chi dung giong NetworkX
            return x
    raise RuntimeError("PageRank khong hoi tu sau max_iter vong")
