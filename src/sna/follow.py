"""Gợi ý người nên theo dõi trên mạng có hướng, theo cách Twitter công bố năm 2013 (Who to Follow).

follows[u] là danh sách những người mà u theo dõi.
"""

import gzip
from collections import Counter
from math import log


def read_follows(path):
    """Đọc file "a b" (a theo dõi b), nhận cả file .gz. Trả về (follows, id_of)."""
    id_of, follows = {}, []
    with (gzip.open if str(path).endswith(".gz") else open)(path, "rt", encoding="utf-8") as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            a, b = line.split()[:2]
            for x in (a, b):
                if x not in id_of:
                    id_of[x] = len(follows)
                    follows.append([])
            if a != b:
                follows[id_of[a]].append(id_of[b])
    return [list(dict.fromkeys(row)) for row in follows], id_of


def follower_counts(follows):
    count = [0] * len(follows)
    for row in follows:
        for v in row:
            count[v] += 1
    return count


def best(score, follows, u, k):
    """k người điểm cao nhất, bỏ chính u và những người u đã theo dõi."""
    known = {u, *follows[u]}
    return sorted((v for v in score if v not in known), key=lambda v: (-score[v], v))[:k]


def follow_adamic_adar(follows, u):
    """Bạn của bạn: v được nhiều người mà u theo dõi cùng theo dõi; người theo dõi ít tài khoản thì tính nặng hơn."""
    score = {}
    for w in follows[u]:
        for v in follows[w]:
            score[v] = score.get(v, 0.0) + 1 / log(1 + len(follows[w]))
    return score


def visits(follows, u, rnd, steps=10000, reset=0.15):
    """Đi ngẫu nhiên theo hướng theo dõi, mỗi bước quay về u với xác suất reset. Đếm số lần ghé từng người."""
    count = Counter()
    x = u
    for _ in range(steps):
        if not follows[x] or rnd.random() < reset:
            x = u
        else:
            x = follows[x][int(rnd.random() * len(follows[x]))]
            count[x] += 1
    del count[u]
    return count


def salsa(follows, circle, rounds=2):
    """Điểm của những người được vòng tin cậy theo dõi.

    circle: người trong vòng tin cậy -> điểm ban đầu. Mỗi vòng lặp, điểm đi theo cạnh sang người được theo dõi
    rồi đi ngược về, lần nào cũng chia đều.
    """
    total = sum(circle.values())
    left = {h: x / total for h, x in circle.items() if follows[h]}
    fans = Counter(v for h in left for v in follows[h])      # so nguoi trong vong tin cay theo doi v
    for i in range(rounds):
        right = dict.fromkeys(fans, 0.0)
        for h, x in left.items():
            share = x / len(follows[h])
            for v in follows[h]:
                right[v] += share
        if i < rounds - 1:
            left = {h: sum(right[v] / fans[v] for v in follows[h]) for h in left}
    return right


def who_to_follow(follows, u, rnd, size=500, rounds=2):
    """Lấy size người hay ghé nhất làm vòng tin cậy rồi chạy SALSA trên những người họ theo dõi."""
    circle = dict(visits(follows, u, rnd).most_common(size))
    return salsa(follows, circle, rounds) if circle else {}
