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
    assert len(at.tabs) == 5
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


def test_app_simulation_tab():
    at = new_app().run()
    at.selectbox(key="seed_by").select("Degree (số bạn)")
    at.select_slider(key="seeds_k").set_value(1)
    at.selectbox(key="who").select("16")
    at.selectbox(key="link_score").select("Số bạn chung")
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    notes = " ".join(m.value for m in at.markdown)
    assert "người biết tin sau" in notes and "Mạng vỡ nhanh nhất" in notes
    table = next(d.value for d in at.dataframe if "Bạn chung" in d.value.columns)
    assert table["Bạn chung"].tolist() == sorted(table["Bạn chung"], reverse=True)
    assert "5" not in table["Người"].tolist()                 # 5 da la ban cua 16


def test_app_simulate_again():
    at = new_app().run()
    at.button(key="again").click().run()
    assert not at.exception and at.session_state["turn"] == 1
    at.selectbox(key="who").select("5").run()
    assert at.session_state["turn"] == 1                      # doi lua chon khac thi khong mo phong lai


@pytest.mark.parametrize("text", ["a b", "a b\nb c\na c", "a a", "a,b\nc,d\nd,e"])
def test_app_tiny_upload(text):
    at = new_app().run()
    at.selectbox(key="dataset").select("Tải tệp của bạn lên…").run()
    at.file_uploader(key="upload").upload("mang.txt", text.encode(), "text/plain").run()
    assert not at.exception, [e.value for e in at.exception]
    assert len(at.tabs) == 5
