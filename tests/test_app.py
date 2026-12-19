"""Kiểm tra giao diện Streamlit (chạy không cần trình duyệt) và phần vẽ hình."""

from pathlib import Path

import numpy as np
import pytest

from sna.io import load_graph
from web import viz

ROOT = Path(__file__).resolve().parent.parent
apptest = pytest.importorskip("streamlit.testing.v1")


def new_app():
    return apptest.AppTest.from_file(str(ROOT / "app.py"), default_timeout=120)


def test_layout_and_groups():
    g = load_graph(ROOT / "data" / "karate.txt")
    pos = viz.layout(g)
    assert pos.shape == (34, 2) and np.isfinite(pos).all()
    comm = [0, 1, 1, 2, 1]
    assert viz.groups_of(comm) == [[1, 2, 4], [0], [3]]       # dong nhat dung truoc
    assert viz.community_number(comm) == {1: 1, 0: 2, 2: 3}


def test_app_karate_default():
    at = new_app().run()
    assert not at.exception, [e.value for e in at.exception]
    overview = {m.label: m.value for m in at.sidebar.metric}
    assert overview["Số người"] == "34" and overview["Số quan hệ"] == "78"
    assert len(at.tabs) == 4
    kpi = {m.label: m.value for m in at.main.metric}
    assert kpi["Modularity Q"] == "0,4156" and kpi["Xếp đúng nhóm thật"] == "32/34"


def test_app_shortest_path():
    at = new_app().run()
    at.selectbox(key="src").select("15")
    at.selectbox(key="dst").select("16")
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    assert any("5 bước" in s.value for s in at.success)


def test_app_same_person_warns():
    at = new_app().run()
    at.selectbox(key="src").select("3")
    at.selectbox(key="dst").select("3")
    at.run()
    assert any("khác nhau" in w.value for w in at.warning)


def test_app_facebook_subgraph():
    at = new_app().run()
    at.selectbox(key="dataset").select("Facebook SNAP (4.039 người)")
    at.run()
    at.select_slider(key="fb_k").set_value(250)
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    overview = {m.label: m.value for m in at.sidebar.metric}
    assert overview["Số người"] == "250" and overview["Số quan hệ"] == "1.418"
