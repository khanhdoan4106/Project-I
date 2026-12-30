"""Chia cộng đồng chồng nhau, phỏng theo SimClusters mà X công bố.

Bước 1: hai người được cùng một nhóm người theo dõi thì giống nhau (độ giống cosine).
Bước 2: chia những người được theo dõi vào các cộng đồng, mỗi người nhiều nhất một cộng đồng (KnownFor).
Bước 3: ai theo dõi nhiều người của cộng đồng nào thì quan tâm tới cộng đồng đó, có thể nhiều cộng đồng (InterestedIn).
X dùng lấy mẫu Metropolis–Hastings ở bước 2; ở đây thay bằng lan truyền nhãn có trọng số cho đơn giản.
"""

from collections import Counter


def similar_people(follows, min_sim=0.2, min_fans=5, max_follows=500):
    """Đồ thị giống nhau: sim[a][b] = số người cùng theo dõi a và b / căn(số người theo dõi a * số người theo dõi b).

    Như X, chỉ xét người được theo dõi nhiều (từ min_fans người trở lên). Bỏ qua người theo dõi quá max_follows
    tài khoản vì họ nối gần như ai với ai, vừa chậm vừa ít ý nghĩa.
    """
    fans = [[] for _ in follows]
    for u, row in enumerate(follows):
        if len(row) <= max_follows:
            for v in row:
                fans[v].append(u)
    size = [len(row) for row in fans]
    known = [[v for v in row if size[v] >= min_fans] if len(row) <= max_follows else [] for row in follows]
    sim = []
    for a, row in enumerate(fans):
        both = Counter()
        if size[a] >= min_fans:
            for u in row:
                both.update(known[u])
        sim.append({b: c / (size[a] * size[b]) ** 0.5 for b, c in both.items()
                    if b != a and c >= min_sim * (size[a] * size[b]) ** 0.5})
    return sim


def known_for(sim, rnd, max_iter=30):
    """Lan truyền nhãn trên đồ thị giống nhau: mỗi người theo nhãn có tổng độ giống lớn nhất. Không giống ai thì là None."""
    label = [u if row else None for u, row in enumerate(sim)]
    order = [u for u, row in enumerate(sim) if row]
    for _ in range(max_iter):
        rnd.shuffle(order)
        moved = 0
        for u in order:
            weight = {}
            for v, s in sim[u].items():
                weight[label[v]] = weight.get(label[v], 0.0) + s
            most = max(weight.values())
            if weight.get(label[u], 0.0) < most:
                label[u] = rnd.choice(sorted(c for c, w in weight.items() if w == most))
                moved += 1
        if moved <= len(order) // 1000:      # gan nhu khong ai doi nua
            break
    return label


def interested_in(follows, label, min_follows=2):
    """Mỗi người quan tâm tới những cộng đồng mà mình theo dõi từ min_follows người trở lên."""
    out = []
    for row in follows:
        count = Counter(label[v] for v in row if label[v] is not None)
        out.append({c for c, k in count.items() if k >= min_follows})
    return out
