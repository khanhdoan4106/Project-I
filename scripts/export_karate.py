"""Xuất mạng Karate Club từ NetworkX ra file trong data/ (chỉ cần chạy một lần).

Cách chạy (từ thư mục gốc của repo):
    python scripts/export_karate.py
"""

from pathlib import Path

import networkx as nx

DATA = Path(__file__).resolve().parent.parent / "data"


def main():
    g = nx.karate_club_graph()

    with open(DATA / "karate.txt", "w", encoding="utf-8", newline="\n") as f:
        for u, v in sorted(g.edges()):
            f.write(f"{u} {v}\n")

    # Nhóm thật của mỗi người, dùng để so với kết quả Louvain
    with open(DATA / "karate_labels.txt", "w", encoding="utf-8", newline="\n") as f:
        for u in sorted(g.nodes()):
            f.write(f"{u} {g.nodes[u]['club']}\n")

    print(f"{g.number_of_nodes()} nodes, {g.number_of_edges()} edges")


if __name__ == "__main__":
    main()
