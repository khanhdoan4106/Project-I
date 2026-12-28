"""Dự đoán cặp người sẽ kết bạn dựa trên bạn chung."""

import heapq
from math import log

from .graph import Graph


def common_neighbors(g, u, v):
    return len(g.adj[u] & g.adj[v])


def jaccard(g, u, v):
    both = len(g.adj[u] & g.adj[v])
    either = len(g.adj[u]) + len(g.adj[v]) - both
    return both / either if either else 0.0


def adamic_adar(g, u, v):
    # ban chung cang it ban thi cang dang ke; ban chung luon co bac >= 2 nen log > 0
    return sum(1 / log(len(g.adj[w])) for w in g.adj[u] & g.adj[v])


def strangers(g, u):
    """Những người chưa quen u nhưng có ít nhất một bạn chung với u."""
    found = set()
    for w in g.adj[u]:
        found |= g.adj[w]
    return found - g.adj[u] - {u}


def suggest(g, u, score, k=10):
    """k người nên gợi ý kết bạn cho u: danh sách (người, điểm), điểm cao trước."""
    scored = [(v, score(g, u, v)) for v in strangers(g, u)]
    return sorted(scored, key=lambda x: (-x[1], x[0]))[:k]


def walk_scores(g, u, steps=3, alpha=0.85):
    """Đi ngẫu nhiên từ u, mỗi bước đi tiếp với xác suất alpha: số lần trung bình ghé từng người.

    Khác các cách trên, đi 3 bước thì tính cả những đường nối dài hơn bạn chung.
    """
    here = {u: 1.0}
    score = {}
    for _ in range(steps):
        there = {}
        for x, p in here.items():
            for v in g.adj[x]:
                there[v] = there.get(v, 0.0) + alpha * p / len(g.adj[x])
        for v, p in there.items():
            score[v] = score.get(v, 0.0) + p
        here = there
    return score


def suggest_walk(g, u, k=10, steps=3):
    """Giống suggest nhưng chấm điểm bằng đi ngẫu nhiên."""
    scored = [(v, x) for v, x in walk_scores(g, u, steps).items() if v != u and v not in g.adj[u]]
    return sorted(scored, key=lambda x: (-x[1], x[0]))[:k]


def top_pairs(g, score, k):
    """k cặp chưa quen có điểm cao nhất trong cả mạng: danh sách (u, v, điểm) với u < v."""
    pairs = ((u, v, score(g, u, v)) for u in range(g.num_vertices()) for v in strangers(g, u) if u < v)
    return heapq.nsmallest(k, pairs, key=lambda x: (-x[2], x[0], x[1]))


def hide_edges(g, fraction, rnd):
    """Giấu ngẫu nhiên một phần cạnh. Trả về (mạng còn lại, các cạnh bị giấu); chỉ số đỉnh giữ nguyên."""
    edges = [(u, v) for u in range(g.num_vertices()) for v in sorted(g.adj[u]) if u < v]
    hidden = set(rnd.sample(edges, round(fraction * len(edges))))
    rest = Graph()
    for name in g.name_of:
        rest.add_vertex(name)
    for u, v in edges:
        if (u, v) not in hidden:
            rest.add_edge(g.name_of[u], g.name_of[v])
    return rest, hidden


def sample_non_edges(g, k, rnd):
    """k cặp khác nhau không quen nhau trong g, chọn ngẫu nhiên."""
    n = g.num_vertices()
    if k > n * (n - 1) // 2 - g.num_edges():
        raise ValueError("Mạng không đủ cặp chưa quen để lấy mẫu")
    pairs = set()
    while len(pairs) < k:
        u, v = sorted(rnd.sample(range(n), 2))
        if v not in g.adj[u]:
            pairs.add((u, v))
    return pairs


def auc(positive, negative):
    """Xác suất một điểm trong positive cao hơn một điểm trong negative (bằng nhau tính 0,5)."""
    marked = sorted([(x, 1) for x in positive] + [(x, 0) for x in negative])
    wins = below = 0.0
    i = 0
    while i < len(marked):
        j = i
        while j < len(marked) and marked[j][0] == marked[i][0]:
            j += 1                           # gom cac diem bang nhau
        pos = sum(kind for _, kind in marked[i:j])
        neg = j - i - pos
        wins += pos * (below + neg / 2)
        below += neg
        i = j
    return wins / (len(positive) * len(negative))
