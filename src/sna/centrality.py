"""Các độ đo mức độ quan trọng: Degree, Closeness, Betweenness."""

from collections import deque

from .traversal import bfs_distances


def degree_centrality(g):
    n = g.num_vertices()
    if n <= 1:
        return [1.0] * n             # quy uoc giong NetworkX
    return [g.degree(u) / (n - 1) for u in range(n)]


def closeness_centrality(g):
    n = g.num_vertices()
    c = [0.0] * n
    for u in range(n):
        dist = bfs_distances(g, u)
        reach = [d for d in dist if d > 0]   # khoang cach toi cac dinh khac toi duoc
        total = sum(reach)
        if total > 0 and n > 1:
            r = len(reach)
            c[u] = r / total
            c[u] *= r / (n - 1)              # wf_improved: phat thanh phan nho
    return c


def count_paths(g, s):
    """Lượt 1 của Brandes: BFS từ s, đếm số đường ngắn nhất tới từng đỉnh."""
    n = g.num_vertices()
    stack = []
    pred = [[] for _ in range(n)]
    sigma = [0] * n
    sigma[s] = 1
    dist = [-1] * n
    dist[s] = 0
    q = deque([s])
    while q:
        u = q.popleft()
        stack.append(u)
        for v in g.adj[u]:
            if dist[v] == -1:
                dist[v] = dist[u] + 1
                q.append(v)
            if dist[v] == dist[u] + 1:       # u dung ngay truoc v
                sigma[v] += sigma[u]
                pred[v].append(u)
    return stack, pred, sigma, dist


def betweenness_centrality(g):
    n = g.num_vertices()
    bc = [0.0] * n
    for s in range(n):
        stack, pred, sigma, _ = count_paths(g, s)
        # luot 2: di nguoc, don dong gop ve nguon
        delta = [0.0] * n
        while stack:
            w = stack.pop()
            for u in pred[w]:
                delta[u] += sigma[u] / sigma[w] * (1 + delta[w])
            if w != s:
                bc[w] += delta[w]
    if n > 2:
        scale = 1 / ((n - 1) * (n - 2))      # moi cap dem 2 lan nen khong chia 2 nua
        bc = [x * scale for x in bc]
    return bc


def approx_closeness(g, sources):
    """Ước lượng Closeness: chỉ chạy BFS từ các đỉnh mẫu rồi lấy khoảng cách trung bình tới chúng."""
    n = g.num_vertices()
    total, reached = [0] * n, [0] * n
    for s in sources:
        for u, d in enumerate(bfs_distances(g, s)):
            if d > 0:
                total[u] += d
                reached[u] += 1
    c = [0.0] * n
    chosen = set(sources)
    for u in range(n):
        k = len(chosen) - (u in chosen)      # so dinh mau khac u
        if total[u] > 0:
            c[u] = reached[u] / total[u] * reached[u] / k
    return c


def approx_betweenness(g, sources):
    """Ước lượng Betweenness: chỉ chạy Brandes từ các đỉnh mẫu.

    Nếu cộng thẳng như Brandes thì người đứng sát đỉnh mẫu được điểm quá cao. Vì vậy mỗi đường đi
    s..t chỉ tính cho u một phần d(s, u) / d(s, t); chiều t..s bù phần còn lại (Geisberger và cộng sự, 2008).
    """
    n = g.num_vertices()
    bc = [0.0] * n
    for s in sources:
        stack, pred, sigma, dist = count_paths(g, s)
        delta = [0.0] * n
        while stack:
            w = stack.pop()
            if w == s:
                continue
            for u in pred[w]:
                delta[u] += sigma[u] / sigma[w] * (1 / dist[w] + delta[w])
            bc[w] += delta[w] * dist[w]
    if n > 2 and len(sources) > 0:
        scale = 2 * n / len(sources) / ((n - 1) * (n - 2))
        bc = [x * scale for x in bc]
    return bc
