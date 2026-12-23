"""Mô phỏng lan truyền thông tin theo mô hình Independent Cascade."""

import random


def cascade(g, seeds, p, rnd):
    """Một lần lan truyền. Trả về danh sách từng đợt: đợt 0 là người khởi đầu."""
    informed = set(seeds)
    rounds = [sorted(informed)]
    while rounds[-1]:
        new = []
        for u in rounds[-1]:
            for v in g.adj[u]:
                # moi nguoi vua biet tin chi duoc thu ke cho tung ban dung mot lan
                if v not in informed and rnd.random() < p:
                    informed.add(v)
                    new.append(v)
        rounds.append(new)
    return rounds[:-1]                       # bo dot cuoi rong


def average_spread(g, seeds, p, runs=200, seed=42):
    """Số người biết tin trung bình (tính cả người khởi đầu) sau nhiều lần mô phỏng."""
    rnd = random.Random(seed)
    return sum(sum(map(len, cascade(g, seeds, p, rnd))) for _ in range(runs)) / runs


def random_spread(g, k, p, runs=200, seed=42):
    """Như average_spread nhưng mỗi lần chọn lại k người khởi đầu ngẫu nhiên."""
    rnd = random.Random(seed)
    people = range(g.num_vertices())
    return sum(sum(map(len, cascade(g, rnd.sample(people, k), p, rnd))) for _ in range(runs)) / runs
