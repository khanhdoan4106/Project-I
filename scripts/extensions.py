"""Thực nghiệm tuần 6: lan truyền thông tin, dự đoán kết bạn, độ bền của mạng.

Chạy trên Karate Club và Facebook, ghi kết quả vào docs/mo-rong.md.
Betweenness trên Facebook mất vài phút, nên điểm các độ đo được lưu tạm ở data/raw/ để lần sau
không phải tính lại (xoá tệp do-do-*.json nếu sửa thuật toán hoặc dữ liệu).

Cách chạy (từ thư mục gốc của repo):
    python scripts/extensions.py
"""

import json
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from sna.centrality import (  # noqa: E402
    betweenness_centrality,
    closeness_centrality,
    degree_centrality,
)
from sna.compare import ranking  # noqa: E402
from sna.io import load_graph  # noqa: E402
from sna.linkpred import (  # noqa: E402
    adamic_adar,
    auc,
    common_neighbors,
    hide_edges,
    jaccard,
    sample_non_edges,
    top_pairs,
)
from sna.pagerank import pagerank  # noqa: E402
from sna.robustness import largest_component_curve, robustness_index  # noqa: E402
from sna.spread import average_spread, random_spread  # noqa: E402

OUT = ROOT / "docs" / "mo-rong.md"

MEASURES = {
    "Degree": degree_centrality,
    "Closeness": closeness_centrality,
    "Betweenness": betweenness_centrality,
    "PageRank": pagerank,
}
SCORES = {"Số bạn chung": common_neighbors, "Jaccard": jaccard, "Adamic–Adar": adamic_adar}
RANDOM = "Ngẫu nhiên"
RUNS = 1000                                  # so lan mo phong lan truyen
SHUFFLES = 20                                # so thu tu xoa ngau nhien
SPLITS = 5                                   # so lan giau canh
REMOVED = [0.01, 0.05, 0.1, 0.2, 0.5]


def measures(name, g):
    """Điểm của 4 độ đo, đọc lại từ data/raw/ nếu đã tính."""
    cache = ROOT / "data" / "raw" / f"do-do-{name}.json"
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))
    with ProcessPoolExecutor(len(MEASURES)) as pool:
        jobs = {m: pool.submit(f, g) for m, f in MEASURES.items()}
        vals = {m: job.result() for m, job in jobs.items()}
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(vals), encoding="utf-8")
    return vals


def num(x, digits):
    return f"{x:.{digits}f}".replace(".", ",")


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|---" * len(head) + "|"] + [
        "| " + " | ".join(row) + " |" for row in rows] + [""]


def spread_section(pool, g, orders, k, ps):
    jobs = {(name, p): pool.submit(average_spread, g, order[:k], p, RUNS)
            for name, order in orders.items() for p in ps}
    jobs |= {(RANDOM, p): pool.submit(random_spread, g, k, p, RUNS) for p in ps}
    rows = [[name] + [num(jobs[name, p].result(), 1) for p in ps] for name in [*orders, RANDOM]]
    return [f"Số người biết tin trung bình sau {RUNS} lần mô phỏng, bắt đầu từ {k} người:", ""] + table(
        ["Cách chọn người khởi đầu"] + [f"p = {num(p, 2)}" for p in ps], rows)


def link_trial(g, seed):
    # mot lan giau 10% canh: AUC va ti le doan trung cua tung cach cham diem
    rnd = random.Random(seed)
    rest, hidden = hide_edges(g, 0.1, rnd)
    others = sample_non_edges(g, len(hidden), rnd)      # cap khong quen nhau trong mang day du
    out = {}
    for name, f in SCORES.items():
        a = auc([f(rest, u, v) for u, v in hidden], [f(rest, u, v) for u, v in others])
        top = top_pairs(rest, f, min(len(hidden), 1000))
        out[name] = a, sum((u, v) in hidden for u, v, _ in top) / len(top)
    n = g.num_vertices()
    # chon bua mot cap chua quen thi trung canh bi giau voi xac suat nay
    chance = len(hidden) / (n * (n - 1) // 2 - rest.num_edges())
    return out, chance, len(hidden), min(len(hidden), 1000)


def link_section(pool, g):
    trials = list(pool.map(link_trial, [g] * SPLITS, range(SPLITS)))
    _, chance, hidden, k = trials[0]
    rows = []
    for name in SCORES:
        a = sum(t[0][name][0] for t in trials) / SPLITS
        hit = sum(t[0][name][1] for t in trials) / SPLITS
        rows.append([name, num(a, 3), num(100 * hit, 1) + "%"])
    rows.append(["Đoán bừa", "0,500", num(100 * chance, 1) + "%"])
    return [f"Giấu 10% số cạnh ({hidden} cạnh), trung bình {SPLITS} lần giấu khác nhau:", ""] + table(
        ["Cách chấm điểm", "AUC", f"Đoán trúng trong {k} cặp điểm cao nhất"], rows)


def robust_section(g, orders):
    n = g.num_vertices()
    curves = {name: largest_component_curve(g, order) for name, order in orders.items()}
    rnd = random.Random(42)
    shuffled = [largest_component_curve(g, rnd.sample(range(n), n)) for _ in range(SHUFFLES)]
    curves[RANDOM] = [sum(c) / SHUFFLES for c in zip(*shuffled)]
    rows = [[name] + [num(100 * c[round(f * n)] / n, 1) + "%" for f in REMOVED] + [num(robustness_index(c), 3)]
            for name, c in curves.items()]
    return ["Thành phần liên thông lớn nhất còn bao nhiêu phần trăm số người ban đầu:", ""] + table(
        ["Thứ tự xoá"] + [f"Xoá {f:.0%}" for f in REMOVED] + ["Chỉ số R"], rows)


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # pyright: ignore[reportAttributeAccessIssue]
    lines = [
        "# Lan truyền thông tin, dự đoán kết bạn, độ bền của mạng",
        "",
        "Tạo bằng `python scripts/extensions.py`. Nhận xét nằm trong [bao-cao-thuc-nghiem.md](bao-cao-thuc-nghiem.md).",
        "",
        "- **Lan truyền**: mô hình Independent Cascade, người vừa biết tin kể cho từng bạn đúng một lần, thành công với xác suất p.",
        "- **Dự đoán kết bạn**: giấu bớt cạnh rồi xem các cặp bị giấu có được chấm điểm cao không."
        " AUC là xác suất một cặp bị giấu có điểm cao hơn một cặp không quen nhau.",
        "- **Độ bền**: xoá dần người theo thứ hạng tính một lần trên mạng ban đầu."
        " R là trung bình tỉ lệ thành phần lớn nhất qua mọi lần xoá, càng cao càng bền.",
        "",
    ]
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) // 2)) as pool:   # chua lai nua so nhan cho may
        for title, name, file, k, ps in [
            ("Karate Club", "karate", "karate.txt", 3, [0.05, 0.1, 0.2]),
            ("Facebook (SNAP)", "facebook", "facebook_combined.txt", 10, [0.01, 0.02, 0.05]),
        ]:
            print(title, flush=True)
            g = load_graph(ROOT / "data" / file)
            orders = {m: ranking(v) for m, v in measures(name, g).items()}
            lines += [f"## {title}", "", "### Lan truyền thông tin", ""] + spread_section(pool, g, orders, k, ps)
            lines += ["### Dự đoán kết bạn", ""] + link_section(pool, g)
            lines += ["### Độ bền", ""] + robust_section(g, orders)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("Đã ghi", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
