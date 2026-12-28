"""Chia cộng đồng bằng lan truyền nhãn, dùng để so với Louvain."""

from collections import Counter


def label_propagation(g, rnd, max_iter=100):
    """Mỗi người lần lượt theo nhãn mà nhiều bạn mình đang mang nhất, tới khi không ai đổi nữa."""
    n = g.num_vertices()
    label = list(range(n))                   # ban dau moi nguoi mot nhan rieng
    order = list(range(n))
    for _ in range(max_iter):
        rnd.shuffle(order)
        moved = False
        for u in order:
            if not g.adj[u]:
                continue
            count = Counter(label[v] for v in g.adj[u])
            most = max(count.values())
            if count[label[u]] < most:       # nhan dang mang da nhieu nhat thi giu nguyen
                label[u] = rnd.choice(sorted(x for x in count if count[x] == most))
                moved = True
        if not moved:
            break
    return label
