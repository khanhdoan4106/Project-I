"""So sánh cách các độ đo xếp hạng mọi người."""


def ranking(values):
    # chi so dinh xep tu cao xuong thap, bang nhau thi chi so nho truoc
    return sorted(range(len(values)), key=lambda u: (-values[u], u))


def top_k(values, k):
    return set(ranking(values)[:k])


def overlap(a, b, k):
    """Tỉ lệ người chung trong top k của hai độ đo (0..1)."""
    return len(top_k(a, k) & top_k(b, k)) / k


def ranks(values):
    """Hạng của từng đỉnh (1 = thấp nhất), các giá trị bằng nhau lấy hạng trung bình."""
    order = sorted(range(len(values)), key=lambda u: values[u])
    r = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for t in range(i, j + 1):
            r[order[t]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(a, b):
    """Hệ số tương quan hạng Spearman: Pearson trên hạng trung bình."""
    ra, rb = ranks(a), ranks(b)
    n = len(ra)
    ma, mb = sum(ra) / n, sum(rb) / n
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    va = sum((x - ma) ** 2 for x in ra)
    vb = sum((y - mb) ** 2 for y in rb)
    if va == 0 or vb == 0:
        return float(ra == rb)               # moi nguoi bang diem nhau: khong chia duoc
    return cov / (va * vb) ** 0.5


def rank_of(values, u):
    """Vị trí của đỉnh u trong bảng xếp hạng (1 = đứng đầu)."""
    return ranking(values).index(u) + 1
