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


def directed_pagerank(follows, weight=None, alpha=0.85, tol=1e-6, max_iter=300):
    """PageRank trên mạng có hướng: điểm chỉ truyền từ người theo dõi sang người được theo dõi.

    follows[u] là danh sách người u theo dõi. weight[u] (nếu có) là trọng số của từng cạnh, cạnh nặng nhận nhiều điểm hơn.
    Dừng khi tổng thay đổi dưới tol; không nhân với n như pagerank vì mạng lớn sẽ dừng quá sớm.
    """
    n = len(follows)
    total = [sum(row) for row in weight] if weight else [len(row) for row in follows]
    x = [1 / n] * n
    for _ in range(max_iter):
        new = [0.0] * n
        lost = 0.0
        for u, row in enumerate(follows):
            if not total[u]:
                lost += x[u]                 # khong theo doi ai: chia deu cho ca mang
                continue
            share = alpha * x[u] / total[u]
            if weight:
                for v, w in zip(row, weight[u]):
                    new[v] += share * w
            else:
                for v in row:
                    new[v] += share
        base = (1 - alpha + alpha * lost) / n
        new = [p + base for p in new]
        err = sum(abs(a - b) for a, b in zip(new, x))
        x = new
        if err < tol:
            return x
    raise RuntimeError("PageRank khong hoi tu sau max_iter vong")
