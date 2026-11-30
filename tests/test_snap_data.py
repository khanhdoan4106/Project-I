"""Kiểm tra file dữ liệu Facebook của SNAP (không tải mạng, chưa có file thì bỏ qua)."""

from pathlib import Path

import pytest

from sna.io import read_edge_list

DATA = Path(__file__).resolve().parent.parent / "data" / "facebook_combined.txt"


@pytest.mark.skipif(not DATA.exists(), reason="chưa tải dữ liệu, chạy scripts/download_data.py")
def test_snap_facebook_data():
    _, stats = read_edge_list(DATA)

    assert stats["nodes"] == 4039
    assert stats["edges"] == 88234
    # File sạch, không có dòng nào bị bỏ qua
    assert sum(stats["skipped"].values()) == 0
