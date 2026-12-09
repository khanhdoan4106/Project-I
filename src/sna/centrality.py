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


def betweenness_centrality(g):
    n = g.num_vertices()
    bc = [0.0] * n
    for s in range(n):
        # luot 1: BFS dem so duong ngan nhat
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
                if dist[v] == dist[u] + 1:   # u dung ngay truoc v
                    sigma[v] += sigma[u]
                    pred[v].append(u)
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
