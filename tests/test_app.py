"""Kiểm tra giao diện Streamlit (chạy không cần trình duyệt) và phần vẽ hình."""

import re
from pathlib import Path

import numpy as np
import pytest

from sna.io import load_graph
from sna.stats import summary
from web import compare, compare_apps, overview, viz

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


def test_chart_data():
    assert [viz._step(t) for t in (17, 60, 61, 1045)] == [1, 2, 5, 50]
    g = load_graph(ROOT / "data" / "facebook_combined.txt")
    assert sum(viz.degree_figure(g).data[0].y) == 4039         # gop khoang khong lam mat nguoi
    curves = {"Degree": [2, 1, 0], "PageRank": [2, 1, 0], "Ngẫu nhiên": [2, 1, 0]}
    colors = [t.line.color for t in viz.removal_figure(curves, 2).data]
    assert colors[1] == viz.MEASURE_COLORS["PageRank"] and len(set(colors)) == 3
    assert list(viz.growth_figure([[0], [1, 2], [3]], 4).data[0].y) == [1, 3, 4]


def test_overview_help():
    g = load_graph(ROOT / "data" / "karate.txt")
    info, vn = summary(g), lambda x, d=0: f"{x:.{d}f}".replace(".", ",")
    for name, end in [("Số người", "= 34"), ("Số quan hệ", "= 78"), ("Bạn TB", "4{,}6"), ("Bạn tối đa", "= 17"),
                      ("Thành phần", "= 1"), ("Mật độ", "0{,}139")]:
        meaning, _, _, here, _ = overview.explain(name, info, "33", vn)
        assert here.endswith(end) and "data:image/svg+xml" in overview.intro_html(name, name, meaning)
    assert "mọi người đều nối được tới nhau" in overview.reading(info, vn)


def test_app_karate_default():
    at = new_app().run()
    assert not at.exception, [e.value for e in at.exception]
    overview = {m.label: m.value for m in at.sidebar.metric}
    assert overview["Số người"] == "34" and overview["Số quan hệ"] == "78"
    assert len(at.tabs) == 7
    kpi = {m.label.split(": ")[-1]: m.value for m in at.main.metric}
    assert kpi["Modularity Q"] == "0,4156" and kpi["Xếp đúng nhóm thật"] == "32/34"


def test_app_overview_button():
    at = new_app().run()
    at.button(key="why_Mật độ").click().run()
    assert not at.exception and any("binom" in x.value for x in at.latex)


def test_app_shortest_path():
    at = new_app().run()
    at.selectbox(key="src").select("15")
    at.selectbox(key="dst").select("16")
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    assert any("<b>5</b> bước" in m.value for m in at.markdown)


def test_app_same_person_warns():
    at = new_app().run()
    at.selectbox(key="src").select("3")
    at.selectbox(key="dst").select("3")
    at.run()
    assert any("khác nhau" in w.value for w in at.warning)


def test_app_facebook_subgraph():
    at = new_app().run()
    at.selectbox(key="dataset").select("Facebook (4.039 người)")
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
    html = [m.value for m in at.markdown if ">Bạn chung</th>" in m.value][-1]      # bang o trang Mo phong
    names = re.findall(r'<td class=""><b>(.*?)</b></td>', html)
    common = [int(x) for x in re.findall(r'<td class="num">(\d+)</td>', html)]
    assert len(names) == len(common) > 0 and common == sorted(common, reverse=True)
    assert "5" not in names                                   # 5 da la ban cua 16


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
    assert len(at.tabs) == 7


@pytest.mark.parametrize("content", ["An;Bình\nBình;Chi\n".encode(), "An Bình\nBình Chi\n".encode("utf-16")])
def test_app_upload_from_windows(content):
    at = new_app().run()
    at.selectbox(key="dataset").select("Tải tệp của bạn lên…").run()
    at.file_uploader(key="upload").upload("mang.csv", content, "text/csv").run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.selectbox(key="src").options == ["An", "Bình", "Chi"]


def test_path_drawn_on_top():
    g = load_graph(ROOT / "data" / "karate.txt")
    fig = viz.network_figure(g, viz.layout(g), [int(x == "33") for x in g.name_of], path=[g.id_of[x] for x in ("0", "8", "33")], phone=True)
    nodes = [t for t in fig.data if t.name]
    assert sum(len(t.x) for t in nodes) == 34 and set(nodes[-2].text) | set(nodes[-1].text) == {"0", "8", "33"}
    assert sorted(t.name for t in nodes if t.showlegend) == ["Cộng đồng 1 (33 người)", "Cộng đồng 2 (1 người)"]


def test_app_tied_pairs():
    at = new_app().run()
    assert any("<b>2 cặp</b> cùng khác nhau nhiều nhất (trùng = 80%)" in m.value for m in at.markdown)


def test_app_upload_guide():
    at = new_app().run()
    at.selectbox(key="dataset").select("Tải tệp của bạn lên…").run()
    assert not at.exception and any("Chọn một tệp ở thanh bên trái" in m.value for m in at.markdown)


def test_app_person():
    at = new_app().run()
    assert at.selectbox(key="person_karate").value == "33"           # mac dinh la nguoi nhieu ban nhat
    at.selectbox(key="person_karate").select("0").run()
    assert not at.exception, [e.value for e in at.exception]
    kpi = {m.label.split(": ")[-1]: m.value for m in at.main.metric}
    assert kpi["Số bạn"] == "16" and kpi["Ngoài nhóm"] == "6/16" and kpi["Cỡ cộng đồng 2"] == "12"
    notes = " ".join(m.value for m in at.markdown)
    assert "<b>Closeness</b>: hạng 1 trên 34 người" in notes


def test_person_figure():
    g = load_graph(ROOT / "data" / "karate.txt")
    u = g.id_of["11"]                                         # chi co mot ban la nguoi 0
    fig = viz.person_figure(g, viz.layout(g), [0] * 34, u)
    assert [t.name for t in fig.data if t.name] == ["Chưa quen (32 người)", "Bạn ở cộng đồng 1 (1 người)", "Người 11"]


def test_app_compare_topics():
    at = new_app().run()
    seen = {"Tìm cộng đồng": "Khi các nhóm lẫn vào nhau", "Đo ảnh hưởng": "Độ đo nào dễ bị bạn ảo đánh lừa?",
            "Gợi ý kết bạn": "Gợi ý 10 người thì trúng bao nhiêu?", "Với mạng xã hội lớn": "Ai sẽ được đăng lại nhiều?"}
    for topic, title in seen.items():
        at.button_group(key="cmp_topic").set_value(topic).run()
        assert not at.exception, [e.value for e in at.exception]
        assert any(title in h.value for h in at.subheader)


def test_compare_notes_match_data():
    d = compare.load()
    dblp = {m: compare.net(d, "com-DBLP", m) for m in (compare.LOUVAIN, compare.LABELS)}
    # cac nhan xet viet san chi dung khi so lieu con nhu the nay
    assert dblp["Louvain"]["q"] > dblp["Lan truyền nhãn"]["q"] and dblp["Louvain"]["f1"] < dblp["Lan truyền nhãn"]["f1"]
    assert compare.at(d["blur"], 0.5)["Louvain"]["f1"] > 0.9 > 0.5 > compare.at(d["blur"], 0.5)["Lan truyền nhãn"]["f1"]
    for name in ("Facebook", "ego-Twitter", "com-DBLP"):
        few = compare.link(d, name, True)["hits"]
        assert min(few, key=few.get) == compare.POPULAR
        # di ngau nhien chi hon ro o ego-Twitter
        assert (few[compare.WALK] - few[compare.AA] > 0.05) == (name == "ego-Twitter")
    five = d["fakes"][1]
    assert five["count"] == 5 and five["Betweenness"] < five["PageRank"] < five["Closeness"] < five["Degree"]


def test_compare_apps_notes_match_data():
    d = compare_apps.load()
    a = compare_apps
    for net in ("com-DBLP", "com-Youtube"):
        f1 = {m: a.comm(d, net, m)["f1"] for m in (a.LOUVAIN, a.LABELS, a.SIM)}
        assert f1[a.SIM] > f1[a.LABELS] > f1[a.LOUVAIN]
    first, second = a.day(d, 4), a.day(d, 5)
    others = (a.MET, a.PR_FOLLOW, a.PR_X)
    assert first[a.FOLLOWERS]["100"] > max(first[m]["100"] for m in others)
    assert second[a.MET]["100"] > second[a.FOLLOWERS]["100"] > second[a.PR_X]["100"] > second[a.PR_FOLLOW]["100"]
    hits = {m: x["hit"] for m, x in d["follow"]["all"].items()}
    assert max(hits, key=hits.get) == a.AA and hits[a.WTF] < hits[a.MCM]
    assert d["friend"]["all"][a.PIXIE]["ms_max"] < d["friend"]["all"][a.WALK]["ms_max"] / 5
    assert all(abs(r["sketch"] / r["bfs"] - 1) < 0.1 for r in d["distance"])
    assert open(ROOT / "docs" / "so-sanh-app-lon.md", encoding="utf-8").read() == a.document(d)
