"""Đo thời gian chạy các thuật toán khi mạng Facebook lớn dần.

Lấy đồ thị con gồm k người đầu tiên (tên 0..k-1) và các cạnh giữa họ.
Kết quả in ra màn hình và ghi vào docs/thoi-gian-chay.md.

Cách chạy (từ thư mục gốc của repo):
    python scripts/benchmark.py
"""

import platform
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from sna.centrality import betweenness_centrality  # noqa: E402
from sna.graph import Graph  # noqa: E402
from sna.io import read_edges  # noqa: E402
from sna.louvain import louvain, modularity  # noqa: E402
from sna.pagerank import pagerank  # noqa: E402
from sna.traversal import bfs_distances, connected_components  # noqa: E402

DATA = ROOT / "data" / "facebook_combined.txt"
OUT = ROOT / "docs" / "thoi-gian-chay.md"
SIZES = [250, 500, 1000, 2000, 4039]
BETWEENNESS_MAX = 1000   # betweenness O(n*m), lớn hơn thì quá lâu


def subgraph_first(edges, k):
    # do thi con gom k nguoi dau tien (ten 0..k-1) va cac canh giua ho
    sub = Graph()
    for v in range(k):
        sub.add_vertex(str(v))
    for a, b in edges:
        if int(a) < k and int(b) < k:
            sub.add_edge(a, b)
    return sub


def timed(f, *args):
    t0 = time.perf_counter()
    out = f(*args)
    return out, (time.perf_counter() - t0) * 1000


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # pyright: ignore[reportAttributeAccessIssue]
    edges = read_edges(DATA)
    rows = []
    for k in SIZES:
        sub = subgraph_first(edges, k)
        _, t_bfs = timed(bfs_distances, sub, 0)
        _, t_cc = timed(connected_components, sub)
        _, t_pr = timed(pagerank, sub)
        comm, t_lv = timed(louvain, sub)
        t_bc = timed(betweenness_centrality, sub)[1] if k <= BETWEENNESS_MAX else None
        row = (k, sub.num_edges(), t_bfs, t_cc, t_pr, t_lv, modularity(sub, comm), len(set(comm)), t_bc)
        rows.append(row)
        print(row)

    lines = [
        "# Thời gian chạy trên dữ liệu Facebook (SNAP)",
        "",
        "Đồ thị con gồm k người đầu tiên (tên 0..k−1) của `data/facebook_combined.txt` và các cạnh giữa họ. "
        "Thời gian tính bằng mili giây, đo một lần, phụ thuộc máy nên chỉ dùng để so xu hướng. "
        f"Betweenness là O(n·m) nên chỉ đo tới {BETWEENNESS_MAX} người.",
        "",
        f"Máy đo: Python {platform.python_version()}, {platform.system()} {platform.release()}. "
        "Tạo lại bằng `python scripts/benchmark.py`.",
        "",
        "| n | m | BFS | Thành phần liên thông | PageRank | Louvain | Modularity | Số cộng đồng | Betweenness |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for k, m, t_bfs, t_cc, t_pr, t_lv, q, nc, t_bc in rows:
        bc = f"{t_bc:.0f}" if t_bc is not None else "–"
        lines.append(f"| {k} | {m} | {t_bfs:.1f} | {t_cc:.1f} | {t_pr:.1f} | {t_lv:.1f} | {q:.3f} | {nc} | {bc} |")
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("Đã ghi", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
