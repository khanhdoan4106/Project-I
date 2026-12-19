"""So sánh xếp hạng của 4 độ đo trên Karate Club và Facebook.

Tính Degree, Closeness, Betweenness, PageRank, rồi so:
- tương quan hạng Spearman giữa từng cặp độ đo,
- tỉ lệ người chung trong top k,
- người nhiều bạn nhất đứng thứ mấy ở các độ đo khác.
Kết quả ghi vào docs/so-sanh-xep-hang.md. Betweenness trên Facebook mất vài phút.

Cách chạy (từ thư mục gốc của repo):
    python scripts/compare_rankings.py
"""

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from sna.centrality import (  # noqa: E402
    betweenness_centrality,
    closeness_centrality,
    degree_centrality,
)
from sna.compare import overlap, rank_of, ranking, spearman  # noqa: E402
from sna.io import load_graph  # noqa: E402
from sna.pagerank import pagerank  # noqa: E402

OUT = ROOT / "docs" / "so-sanh-xep-hang.md"
MEASURES = [
    ("Degree", degree_centrality),
    ("Closeness", closeness_centrality),
    ("Betweenness", betweenness_centrality),
    ("PageRank", pagerank),
]
NAMES = [name for name, _ in MEASURES]


def compute(g):
    vals, secs = {}, {}
    for name, f in MEASURES:
        t0 = time.perf_counter()
        vals[name] = f(g)
        secs[name] = time.perf_counter() - t0
        print(f"  {name}: {secs[name]:.1f} s", flush=True)
    return vals, secs


def matrix(title, cell):
    lines = [title, "", "| | " + " | ".join(NAMES) + " |", "|---" * (len(NAMES) + 1) + "|"]
    for a in NAMES:
        lines.append(f"| {a} | " + " | ".join(cell(a, b) for b in NAMES) + " |")
    return lines + [""]


def top_table(g, vals, k):
    lines = ["| Hạng | " + " | ".join(NAMES) + " |", "|---" * (len(NAMES) + 1) + "|"]
    orders = {name: ranking(vals[name])[:k] for name in NAMES}
    for i in range(k):
        lines.append(f"| {i + 1} | " + " | ".join(g.name_of[orders[name][i]] for name in NAMES) + " |")
    return lines + [""]


def leader_ranks(g, vals):
    # nguoi nhieu ban nhat (degree cao nhat) dung thu may o cac do do khac
    lead = ranking(vals["Degree"])[0]
    cells = " | ".join(str(rank_of(vals[name], lead)) for name in NAMES)
    return lead, ["| Người | " + " | ".join(NAMES) + " |", "|---" * (len(NAMES) + 1) + "|",
                  f"| {g.name_of[lead]} ({g.degree(lead)} bạn) | {cells} |", ""]


def section(title, g, ks, top):
    print(title, flush=True)
    vals, secs = compute(g)
    lines = [f"## {title}", "", f"{g.num_vertices()} người, {g.num_edges()} cạnh.", ""]
    lines += matrix("Tương quan hạng Spearman:", lambda a, b: f"{spearman(vals[a], vals[b]):.3f}")
    for k in ks:
        lines += matrix(f"Tỉ lệ người chung trong top {k}:", lambda a, b, k=k: f"{overlap(vals[a], vals[b], k):.2f}")
    lines += [f"Top {top} của từng độ đo:", ""] + top_table(g, vals, top)
    lead, rows = leader_ranks(g, vals)
    lines += ["Người nhiều bạn nhất đứng thứ mấy ở từng độ đo:", ""] + rows
    lines += ["Thời gian tính (giây): " + ", ".join(f"{n} {secs[n]:.1f}" for n in NAMES) + ".", ""]
    return lines


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # pyright: ignore[reportAttributeAccessIssue]
    lines = [
        "# So sánh xếp hạng giữa các độ đo",
        "",
        "Tạo bằng `python scripts/compare_rankings.py`. Spearman = 1 là hai độ đo xếp hạng giống hệt nhau,"
        " 0 là không liên quan. Tỉ lệ top k = số người chung trong top k của hai độ đo chia cho k.",
        "",
    ]
    lines += section("Karate Club", load_graph(ROOT / "data" / "karate.txt"), [5], 5)
    lines += section("Facebook (SNAP)", load_graph(ROOT / "data" / "facebook_combined.txt"), [10, 50], 10)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("Đã ghi", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
