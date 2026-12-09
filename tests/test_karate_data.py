"""Kiểm tra dữ liệu Karate Club trong data/."""

from pathlib import Path

from sna.io import read_edge_list

DATA = Path(__file__).resolve().parent.parent / "data"


def test_karate_edges():
    g, stats = read_edge_list(DATA / "karate.txt")

    assert sorted(int(name) for name in g.name_of) == list(range(34))
    assert stats["edges"] == 78
    assert sum(stats["skipped"].values()) == 0


def test_karate_labels():
    lines = (DATA / "karate_labels.txt").read_text(encoding="utf-8").splitlines()
    # Nhãn "Mr. Hi" có dấu cách nên chỉ tách ở dấu cách đầu tiên
    pairs = [line.split(maxsplit=1) for line in lines]

    assert len(pairs) == 34
    assert sorted(int(u) for u, _ in pairs) == list(range(34))
    assert {club for _, club in pairs} == {"Mr. Hi", "Officer"}
