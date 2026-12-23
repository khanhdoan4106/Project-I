"""Giao diện web của dự án. Chạy:  streamlit run app.py

Năm trang: mạng lưới, tìm đường nối hai người, cộng đồng (Louvain), xếp hạng và so sánh độ đo,
mô phỏng (lan truyền tin, gợi ý kết bạn, độ bền).
Mọi thuật toán lấy từ src/sna; phần vẽ hình nằm trong web/viz.py.
"""

import random
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from sna.centrality import betweenness_centrality, closeness_centrality, degree_centrality  # noqa: E402
from sna.compare import overlap, rank_of, ranking, spearman  # noqa: E402
from sna.graph import Graph  # noqa: E402
from sna.io import load_graph, read_edges  # noqa: E402
from sna.linkpred import adamic_adar, common_neighbors, jaccard, suggest  # noqa: E402
from sna.louvain import louvain, modularity  # noqa: E402
from sna.pagerank import pagerank  # noqa: E402
from sna.robustness import largest_component_curve, robustness_index  # noqa: E402
from sna.spread import average_spread, cascade, random_spread  # noqa: E402
from sna.stats import summary  # noqa: E402
from sna.traversal import bfs_distances, shortest_path  # noqa: E402
from web import viz  # noqa: E402

DATA = ROOT / "data"
KARATE = "Karate Club (34 người)"
FACEBOOK = "Facebook SNAP (4.039 người)"
UPLOAD = "Tải tệp của bạn lên…"
MEASURES = {
    "Degree (số bạn)": degree_centrality,
    "Closeness (độ gần)": closeness_centrality,
    "Betweenness (cầu nối)": betweenness_centrality,
    "PageRank (ảnh hưởng)": pagerank,
}
SHORT = {name: name.split(" (") for name in MEASURES}   # "Degree (số bạn)" -> ["Degree", "số bạn)"]
LINK_SCORES = {"Adamic–Adar": adamic_adar, "Số bạn chung": common_neighbors, "Jaccard": jaccard}
RANDOM = "Ngẫu nhiên"
SLOW = 1500   # tu so nguoi nay, Closeness va Betweenness mat tu vai giay toi vai phut

st.set_page_config(page_title="Phân tích mạng xã hội", layout="wide")
st.markdown(
    """<style>
    .block-container { padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1280px; }
    [class*="st-key-card"] { background: #ffffff; border: 1px solid #dfe3ee; border-radius: 14px;
        padding: 18px 20px 14px; box-shadow: 0 1px 2px rgba(27,34,54,.05), 0 8px 24px rgba(27,34,54,.08); }
    [class*="st-key-card"] h3 { margin: 0 0 2px; padding: 0; }
    [data-testid="stMarkdownContainer"] p.card-note { color: #5d6680; font-size: .85rem; margin: -2px 0 8px; }
    [class*="st-key-stat"] { background: #262f48; border: 1px solid #323c5a; border-radius: 10px; padding: 8px 12px 6px; }
    [class*="st-key-stat"] [data-testid="stMetricLabel"] p { font-size: .8rem; color: #a9b2cc; }
    [class*="st-key-stat"] [data-testid="stMetricValue"] { color: #ffffff; font-size: 1.4rem; font-weight: 600; }
    [class*="st-key-card_kpi"] [data-testid="stMetricValue"] { font-size: 1.9rem; font-weight: 600; }
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color: #a9b2cc; }
    [data-testid="stSidebar"] { box-shadow: 4px 0 24px rgba(27,34,54,.18); }
    [data-testid="stSidebar"] h2 { font-size: 1rem; margin-top: .4rem; }
    .stTabs [role="tablist"] { gap: 4px; background: #e1e5f0; padding: 4px; border-radius: 12px; width: fit-content;
        border: 0 !important; box-shadow: none !important; margin-bottom: 6px; }
    .stTabs [data-testid="stTab"] { height: 38px; padding: 0 16px; border-radius: 9px; font-weight: 500;
        border: 0 !important; color: #4c5571; }
    .stTabs .react-aria-SelectionIndicator { display: none !important; }
    .stTabs [data-testid="stTab"][aria-selected="true"] { background: #ffffff; color: #1b2236; font-weight: 600;
        box-shadow: 0 1px 3px rgba(27,34,54,.18); }
    .note { background: #f4f5fa; border-left: 3px solid #4357c6; border-radius: 0 8px 8px 0;
        padding: 9px 12px; margin: 2px 0 12px; font-size: .9rem; color: #1b2236; line-height: 1.5; }
    .chain { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 2px; margin: 4px 0 12px; }
    .chip { display: inline-flex; align-items: center; gap: 6px; padding: 3px 10px; background: #fff;
        border: 1px solid #dfe3ee; border-radius: 999px; font-weight: 600; color: #1b2236; box-shadow: 0 1px 2px rgba(27,34,54,.08); }
    .dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
    .arrow { color: #5d6680; padding: 0 4px; }
    .mx-title { font-weight: 600; font-size: .95rem; margin: 6px 0 6px; color: #1b2236; }
    .mx-wrap { overflow-x: auto; }
    .mx { border-collapse: separate; min-width: 360px; border-spacing: 0; width: 100%; table-layout: fixed;
        border: 1px solid #dfe3ee !important; border-radius: 10px; overflow: hidden; }
    .mx tr { background: transparent !important; border: 0 !important; }
    .mx th, .mx td { border: 0 !important; border-right: 1px solid #e6e9f2 !important; border-bottom: 1px solid #e6e9f2 !important; padding: 0; }
    .mx tr > :last-child { border-right: 0 !important; }
    .mx tbody tr:last-child > * { border-bottom: 0 !important; }
    .mx th { background: #f4f5fa !important; font-weight: 600; color: #1b2236; font-size: .68rem; text-align: center; padding: 8px 1px; white-space: nowrap; }
    .mx th.mx-row { text-align: left; padding: 0 6px; }
    .mx th:first-child { width: 82px; }
    .mx-sub { display: block; font-weight: 400; color: #5d6680; font-size: .7rem; }
    .mx-cell { display: flex; align-items: center; justify-content: center; height: 46px; font-weight: 600; font-variant-numeric: tabular-nums; }
    .mx-diag { background: #f7f8fb; color: #b3b9c9; font-weight: 400; }
    .mx-hi { box-shadow: inset 0 0 0 2.5px #1b2236; }
    .mx-lo { box-shadow: inset 0 0 0 2.5px #e4683f; }
    .legend { display: flex; flex-wrap: wrap; gap: 6px 16px; align-items: center; font-size: .82rem; color: #5d6680; margin-top: 8px; }
    .ramp { width: 90px; height: 8px; border-radius: 4px; background: linear-gradient(90deg, #dde1f6, #4357c6); display: inline-block; vertical-align: middle; margin: 0 6px; }
    .key { display: inline-block; width: 14px; height: 14px; border-radius: 2px; vertical-align: -2px; margin-right: 5px; background: #fff; }
    </style>""",
    unsafe_allow_html=True,
)


def card(key, title=None, note=None):
    """Khối trắng có bóng; dùng với `with card("ten"):`."""
    box = st.container(key=f"card_{key}")
    if title:
        box.subheader(title)
    if note:
        box.markdown(f'<p class="card-note">{note}</p>', unsafe_allow_html=True)
    return box


def note(html):
    st.markdown(f'<div class="note">{html}</div>', unsafe_allow_html=True)


def vn(x, digits=0):
    """Số kiểu Việt Nam: 4.039 và 0,416."""
    return f"{x:,.{digits}f}".translate(str.maketrans(",.", ".,"))


def plot(fig, key):
    st.plotly_chart(fig, width="stretch", theme=None, key=key,
                    config={"scrollZoom": True, "displaylogo": False, "modeBarButtonsToRemove": ["select2d", "lasso2d"]})


# ------------------------------------------------------------------ dữ liệu và tính toán (có cache)
def subgraph_first(edges, k):
    # do thi con gom k nguoi dau tien (ten 0..k-1) va cac canh giua ho, giong scripts/benchmark.py
    g = Graph()
    for v in range(k):
        g.add_vertex(str(v))
    for a, b in edges:
        if int(a) < k and int(b) < k:
            g.add_edge(a, b)
    return g


@st.cache_resource(show_spinner="Đang đọc dữ liệu…")
def load_data(name, k=0, content=None):
    if name == KARATE:
        g = load_graph(DATA / "karate.txt")
        labels = {}
        for line in (DATA / "karate_labels.txt").read_text(encoding="utf-8").splitlines():
            u, club = line.split(maxsplit=1)
            labels[u] = club
        return g, [labels[name] for name in g.name_of]
    if name == FACEBOOK:
        return subgraph_first(read_edges(DATA / "facebook_combined.txt"), k), None
    g = Graph()
    assert content is not None  # tệp tải lên luôn có nội dung ở nhánh này
    for line in content.decode("utf-8-sig", errors="replace").splitlines():
        parts = line.replace(",", " ").replace("\t", " ").split()
        if len(parts) >= 2 and not line.startswith("#"):
            g.add_edge(parts[0], parts[1])
    return g, None


@st.cache_data(show_spinner="Đang tính độ đo…")
def measure(key, name, _g):
    return MEASURES[name](_g)


@st.cache_data(show_spinner="Đang chạy Louvain…")
def communities(key, _g):
    comm = louvain(_g)
    return comm, modularity(_g, comm)


@st.cache_data(show_spinner="Đang tính bố cục…")
def positions(key, _g):
    return viz.layout(_g)


@st.cache_data(show_spinner="Đang mô phỏng lan truyền…")
def spread_means(key, names, k, p, runs, _g):
    means = {SHORT[m][0]: average_spread(_g, ranking(measure(key, m, _g))[:k], p, runs) for m in names}
    means[RANDOM] = random_spread(_g, k, p, runs)
    return means


@st.cache_data(show_spinner="Đang thử xoá dần từng người…")
def removal_curves(key, names, _g, shuffles=20):
    n = _g.num_vertices()
    curves = {SHORT[m][0]: largest_component_curve(_g, ranking(measure(key, m, _g))) for m in names}
    rnd = random.Random(42)
    runs = [largest_component_curve(_g, rnd.sample(range(n), n)) for _ in range(shuffles)]
    curves[RANDOM] = [sum(c) / shuffles for c in zip(*runs)]
    return curves


def accuracy(comm, truth):
    """Ghép mỗi cộng đồng với nhóm thật chiếm đa số trong nó, đếm số người đúng nhóm."""
    right = 0
    for members in viz.groups_of(comm):
        labels = [truth[u] for u in members]
        right += max(labels.count(x) for x in set(labels))
    return right


def chain_html(g, path, comm):
    colors = viz.community_colors(comm)
    chips = [f'<span class="chip"><span class="dot" style="background:{colors[comm[u]]}"></span>{escape(g.name_of[u])}</span>'
             for u in path]
    return '<div class="chain">' + '<span class="arrow">→</span>'.join(chips) + "</div>"


def mix(a, b, t):
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(ca, cb))


def matrix_html(values, fmt, symbol):
    """Ma trận đối xứng dạng ô màu: đậm = giống nhau; viền mực cặp giống nhất, viền san hô cặp khác nhất."""
    names = list(MEASURES)
    pairs = [(round(values[a][b], 6), a, b) for i, a in enumerate(names) for b in names[i + 1:]]
    hi, lo = max(p[0] for p in pairs), min(p[0] for p in pairs)
    hi_pair = next({a, b} for v, a, b in pairs if v == hi)
    lo_pair = next({a, b} for v, a, b in pairs if v == lo) if lo < hi else None
    span = (1 - lo) or 1
    head = "".join(f'<th>{SHORT[n][0]}<span class="mx-sub">{SHORT[n][1][:-1]}</span></th>' for n in names)
    rows = []
    for a in names:
        cells = []
        for b in names:
            if a == b:
                cells.append('<td><span class="mx-cell mx-diag">—</span></td>')
                continue
            v = values[a][b]
            t = max(0.0, min(1.0, (v - lo) / span))
            cls = "mx-cell" + (" mx-hi" if {a, b} == hi_pair else " mx-lo" if {a, b} == lo_pair else "")
            cells.append(f'<td><span class="{cls}" style="background:{mix("#f1f2fb", "#4357c6", .15 + .85 * t)};'
                         f'color:{"#fff" if t > .55 else "#1b2236"}">{fmt.format(v).replace(".", ",")}</span></td>')
        rows.append(f'<tr><th class="mx-row">{SHORT[a][0]}<span class="mx-sub">{SHORT[a][1][:-1]}</span></th>{"".join(cells)}</tr>')
    a, b = sorted(hi_pair, key=names.index)
    text = f'<b>{SHORT[a][0]}</b> và <b>{SHORT[b][0]}</b> giống nhau nhất ({symbol} = {fmt.format(hi).replace(".", ",")})'
    if lo_pair:
        a, b = sorted(lo_pair, key=names.index)
        text += f'; <b>{SHORT[a][0]}</b> và <b>{SHORT[b][0]}</b> khác nhau nhiều nhất ({symbol} = {fmt.format(lo).replace(".", ",")})'
    html = f'<div class="mx-wrap"><table class="mx"><thead><tr><th></th>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
    return text + ".", html


# ------------------------------------------------------------------ thanh bên
st.title("Phân tích mạng xã hội và phát hiện cộng đồng")
st.caption("Mỗi người là một nút, mỗi quan hệ bạn bè là một cạnh. Màu nút là cộng đồng do Louvain tìm ra (riêng hình lan truyền tô theo đợt biết tin).")

with st.sidebar:
    st.header("Dữ liệu")
    choice = st.selectbox("Bộ dữ liệu", [KARATE, FACEBOOK, UPLOAD], key="dataset")
    if choice == FACEBOOK:
        k = st.select_slider("Số người lấy từ mạng Facebook", [100, 250, 500, 1000, 2000, 4039], value=500, key="fb_k",
                             help="Lấy k người đầu tiên và các quan hệ giữa họ. Mạng càng lớn thì tính và vẽ càng lâu.")
        g, truth = load_data(FACEBOOK, k)
        key = f"fb{k}"
    elif choice == UPLOAD:
        up = st.file_uploader("Tệp danh sách cạnh (mỗi dòng: `a b` hoặc `a,b`)", type=["txt", "csv", "edges"], key="upload")
        if up is None:
            st.info("Chọn một tệp có mỗi dòng là một quan hệ giữa hai người.")
            st.stop()
        content = up.getvalue()
        g, truth = load_data(UPLOAD, content=content)
        key = f"up{hash(content)}"
    else:
        g, truth = load_data(KARATE)
        key = "karate"

if g.num_vertices() == 0:
    st.error("Không đọc được quan hệ nào từ dữ liệu. Kiểm tra lại định dạng tệp.")
    st.stop()

n = g.num_vertices()
info = summary(g)
with st.sidebar:
    st.header("Tổng quan mạng")
    stats = [("Số người", vn(info["n"])), ("Số quan hệ", vn(info["m"])),
             ("Bạn TB", vn(info["avg_degree"], 1)), ("Bạn tối đa", vn(info["max_degree"])),
             ("Thành phần", info["components"]), ("Mật độ", vn(info["density"], 3))]
    for row in range(0, len(stats), 2):
        for col, (label, value) in zip(st.columns(2), stats[row:row + 2]):
            col.container(key=f"stat_{label}").metric(label, value)
    st.caption("Bạn TB: số bạn trung bình. Thành phần: số nhóm rời nhau, không ai trong nhóm này quen ai ở nhóm kia.")

if n > SLOW:
    st.warning(f"Mạng có {vn(n)} người: Closeness và Betweenness có thể mất vài phút ở lần tính đầu.")

comm, q = communities(key, g)
pos = positions(key, g)
groups = viz.groups_of(comm)
number = viz.community_number(comm)
people = sorted(g.name_of, key=lambda s: (0, int(s), "") if s.isdigit() else (1, 0, s))

# ------------------------------------------------------------------ 1. mạng lưới
@st.fragment
def show_net():
    with card("net_controls"):
        c1, c2, c3 = st.columns(3, vertical_alignment="center")
        color_comm = c1.toggle("Tô màu theo cộng đồng", value=True, key="color_comm")
        size_by = c2.selectbox("Kích thước nút theo", ["Đồng đều"] + list(MEASURES), key="size_by")
        label_mode = c3.selectbox("Nhãn nút", ["Tự động", "Tất cả", "Không"], key="label_mode")
    scores = None if size_by == "Đồng đều" else measure(key, size_by, g)
    title = "Dữ liệu tải lên" if choice == UPLOAD else choice.split(" (")[0]
    with card("net", f"{title} – {vn(n)} người",
              "Rê chuột vào nút để xem thông tin, cuộn để phóng to, kéo để di chuyển, bấm chú giải để ẩn/hiện cộng đồng."):
        plot(viz.network_figure(g, pos, comm if color_comm else None, scores, SHORT.get(size_by, [""])[0],
                                labels={"Tự động": "auto", "Tất cả": "all", "Không": "none"}[label_mode]), "plot_net")
    with card("degree", "Phân bố số bạn", "Số người theo số bạn; đuôi dài bên phải là vài người có rất nhiều quan hệ."):
        plot(viz.degree_figure(g), "plot_degree")

# ------------------------------------------------------------------ 2. tìm đường
@st.fragment
def show_path():
    with card("path_controls"):
        c1, c2 = st.columns(2)
        src = c1.selectbox("Người thứ nhất", people, index=0, key="src")
        dst = c2.selectbox("Người thứ hai", people, index=len(people) - 1, key="dst")
    s, t = g.id_of[src], g.id_of[dst]
    if s == t:
        st.warning("Hãy chọn hai người khác nhau.")
    else:
        path = shortest_path(g, s, t)
        if path is None:
            st.error("Hai người này nằm ở hai nhóm rời nhau nên không có đường nối.")
        else:
            with card("path", f"Đường nối người {src} và người {dst}"):
                st.success(f"Đường ngắn nhất dài {len(path) - 1} bước" +
                           (f", qua {len(path) - 2} người trung gian." if len(path) > 2 else ": hai người là bạn của nhau."))
                st.markdown(chain_html(g, path, comm), unsafe_allow_html=True)
                plot(viz.network_figure(g, pos, comm, path=path), "plot_path")
    dist = bfs_distances(g, s)
    far = max(dist)
    with card("reach", f"Từ người {src} đi được tới bao nhiêu người?", "Số người cách đúng 1, 2, 3… bước (bạn, bạn của bạn…), tính bằng BFS."):
        counts = [sum(1 for d in dist if d == step) for step in range(1, far + 1)]
        unreachable = sum(1 for d in dist if d == -1)
        df = pd.DataFrame({"Số bước": range(1, far + 1), "Số người": counts,
                           "Cộng dồn": pd.Series(counts).cumsum()})
        msg = f"Xa nhất là <b>{far}</b> bước; trong 2 bước đã chạm tới <b>{vn(sum(counts[:2]))}</b> người."
        if unreachable:
            msg += f" Có <b>{vn(unreachable)}</b> người không có đường nối tới người này."
        note(msg)
        st.dataframe(df, hide_index=True, width="stretch")

# ------------------------------------------------------------------ 3. cộng đồng
@st.fragment
def show_comm():
    pr = measure(key, "PageRank (ảnh hưởng)", g)
    m1, m2, m3 = st.columns(3)
    with m1.container(key="card_kpi_groups"):
        st.metric("Số cộng đồng", len(groups))
    with m2.container(key="card_kpi_q"):
        st.metric("Modularity Q", vn(q, 4), help="Càng gần 1, các cộng đồng càng tách bạch")
    with m3.container(key="card_kpi_truth"):
        if truth:
            right = accuracy(comm, truth)
            st.metric("Xếp đúng nhóm thật", f"{right}/{n}", help="Mỗi cộng đồng ghép với phe thật chiếm đa số trong nó")
        else:
            st.metric("Cộng đồng lớn nhất", f"{vn(len(groups[0]))} người")
    with card("comm", "Các cộng đồng tìm được", "Thuật toán Louvain, tối ưu modularity."):
        plot(viz.network_figure(g, pos, comm), "plot_comm")
    with card("comm_table", "Thành viên từng cộng đồng", "Người ảnh hưởng nhất = PageRank cao nhất trong nhóm."):
        colors = viz.community_colors(comm)
        rows = []
        for i, members in enumerate(groups):
            lead = max(members, key=lambda u: pr[u])
            shown = ", ".join(g.name_of[u] for u in sorted(members, key=lambda u: -g.degree(u))[:40])
            rows.append({"Cộng đồng": i + 1, "Số người": len(members), "Người ảnh hưởng nhất": g.name_of[lead],
                         "Thành viên (nhiều bạn trước)": shown + (" …" if len(members) > 40 else "")})
        df = pd.DataFrame(rows)

        def paint(col):
            out = []
            for num in col:
                bg = colors[comm[groups[num - 1][0]]]
                out.append(f"background-color: {bg}; color: #ffffff; font-weight: 600; text-align: center")
            return out
        st.table(df.style.apply(paint, subset=["Cộng đồng"]).hide(axis="index"))

# ------------------------------------------------------------------ 4. xếp hạng
@st.fragment
def show_rank():
    with card("rank_controls"):
        c1, c2 = st.columns(2)
        measure_name = c1.selectbox("Độ đo", list(MEASURES), index=3, key="measure")
        k = c2.slider("Số người hiển thị (top k)", 5, 20, 10, key="topk") if n > 5 else n
    scores = measure(key, measure_name, g)
    order = ranking(scores)[:k]
    left, right = st.columns([3, 2])
    with left:
        with card("rank_chart", f"Top {k} theo {SHORT[measure_name][0]}", "Màu thanh là cộng đồng của người đó."):
            plot(viz.ranking_figure(g, scores, order, comm, SHORT[measure_name][0]), "plot_rank")
    with right:
        with card("rank_table", "Bảng xếp hạng"):
            df = pd.DataFrame([{"Hạng": i + 1, "Người": g.name_of[u], "Số bạn": g.degree(u),
                                "Điểm": vn(scores[u], 4), "Nhóm": number[comm[u]]} for i, u in enumerate(order)])
            st.dataframe(df, hide_index=True, width="stretch", height=38 + 35 * len(df))

    if n > SLOW and not st.toggle("Tính đủ 4 độ đo để so sánh (mạng lớn, có thể mất vài phút)", key="compare_big"):
        return
    all_scores = {name: measure(key, name, g) for name in MEASURES}
    with card("compare", "Các độ đo có đồng ý với nhau không?",
              "Spearman so cả bảng xếp hạng (1 = giống hệt); tỉ lệ trùng chỉ nhìn nhóm đứng đầu."):
        rho = {a: {b: spearman(all_scores[a], all_scores[b]) for b in MEASURES} for a in MEASURES}
        ovl = {a: {b: overlap(all_scores[a], all_scores[b], k) for b in MEASURES} for a in MEASURES}
        c1, c2 = st.columns(2, gap="medium")
        for col, values, title, fmt, symbol in [(c1, rho, "Tương quan hạng Spearman ρ", "{:.3f}", "ρ"),
                                                (c2, ovl, f"Tỉ lệ người chung trong top {k}", "{:.0%}", "trùng")]:
            text, html = matrix_html(values, fmt, symbol)
            col.markdown(f'<div class="mx-title">{title}</div><div class="note">{text}</div>{html}', unsafe_allow_html=True)
        st.markdown('<div class="legend"><span>Ít giống<span class="ramp"></span>giống hệt</span>'
                    '<span><span class="key" style="box-shadow:inset 0 0 0 2.5px #1b2236"></span>cặp giống nhau nhất</span>'
                    '<span><span class="key" style="box-shadow:inset 0 0 0 2.5px #e4683f"></span>cặp khác nhau nhiều nhất</span></div>',
                    unsafe_allow_html=True)

    with card("leader", "Người nhiều bạn nhất có phải người ảnh hưởng nhất?"):
        lead = ranking(all_scores["Degree (số bạn)"])[0]
        ranks = {name: rank_of(all_scores[name], lead) for name in MEASURES}
        tops = {name: ranking(all_scores[name])[0] for name in MEASURES}
        worst = max(ranks.values())
        verdict = ("đứng đầu mọi độ đo" if worst == 1 else
                   f"luôn nằm trong top {worst}" if worst <= 3 else f"có độ đo xếp người này tới hạng {worst}")
        note(f"Người <b>{escape(g.name_of[lead])}</b> có nhiều bạn nhất ({g.degree(lead)} bạn) và {verdict}.")
        df = pd.DataFrame([{"Độ đo": SHORT[name][0], f"Hạng của {g.name_of[lead]}": ranks[name],
                            "Người đứng đầu": g.name_of[tops[name]], "Số bạn của người đứng đầu": g.degree(tops[name])}
                           for name in MEASURES])
        st.dataframe(df, hide_index=True, width="stretch")

# ------------------------------------------------------------------ 5. mô phỏng
@st.fragment
def show_sim():
    # mang lon: bo Closeness va Betweenness de khong phai cho vai phut
    usable = [m for m in MEASURES if n <= SLOW or m.startswith(("Degree", "PageRank"))]
    with card("spread_controls"):
        c1, c2, c3 = st.columns(3, gap="medium")
        seed_by = c1.selectbox("Chọn người khởi đầu theo", usable, index=len(usable) - 1, key="seed_by")
        seeds_k = c2.select_slider("Số người khởi đầu", range(1, min(20, n) + 1), min(3, n), key="seeds_k") if n > 1 else 1
        p = c3.select_slider("Xác suất kể tin (p)", [i / 100 for i in range(1, 31)], 0.10 if n <= 100 else 0.02,
                             format_func=lambda x: vn(x, 2), key=f"p_{'nho' if n <= 100 else 'lon'}")
    with card("spread", "Tin lan đi tới đâu?",
              "Một lần mô phỏng Independent Cascade: người vừa biết tin kể cho từng bạn đúng một lần, thành công với xác suất p."):
        # moi lan bam la mot hat giong moi; giu nguyen khi chi doi lua chon khac
        turn = st.session_state.get("turn", 0) + st.button("Mô phỏng lại", icon=":material/refresh:", key="again")
        st.session_state["turn"] = turn
        rounds = cascade(g, ranking(measure(key, seed_by, g))[:seeds_k], p, random.Random(42 + turn))
        note(f"Lần này <b>{vn(sum(map(len, rounds)))}</b> trên {vn(n)} người biết tin sau <b>{len(rounds) - 1}</b> đợt kể.")
        plot(viz.spread_figure(g, pos, rounds), "plot_spread")
    with card("spread_compare", "Nên bắt đầu từ ai?",
              "Số người biết tin trung bình qua nhiều lần mô phỏng, theo cách chọn người khởi đầu."):
        plot(viz.bar_figure(spread_means(key, usable, seeds_k, p, 200 if n <= SLOW else 50, g), "Số người biết tin"),
             "plot_spread_compare")

    with card("suggest", "Gợi ý kết bạn", "Những người chưa quen nhưng có bạn chung, điểm cao đứng trước."):
        c1, c2 = st.columns(2)
        who = c1.selectbox("Gợi ý cho", people, key="who")
        by = c2.selectbox("Cách chấm điểm", list(LINK_SCORES), key="link_score")
        u = g.id_of[who]
        rows = [{"Người": g.name_of[v], "Điểm": vn(x, 3), "Bạn chung": common_neighbors(g, u, v),
                 "Cộng đồng": number[comm[v]]} for v, x in suggest(g, u, LINK_SCORES[by], 10)]
        if rows:
            st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
        else:
            st.info(f"Không có ai vừa chưa quen người {who} vừa có bạn chung với người này.")

    with card("robust", "Mạng bền tới đâu khi mất dần người?",
              "Cỡ nhóm liên thông lớn nhất còn lại khi xoá người theo từng thứ tự; đường rơi nhanh là mạng dễ vỡ."):
        curves = removal_curves(key, usable, g)
        index = {name: robustness_index(c) for name, c in curves.items()}
        weak = min(index, key=lambda name: index[name])
        note(f"Mạng vỡ nhanh nhất khi xoá theo <b>{weak}</b> (R = {vn(index[weak], 3)}); "
             f"xoá ngẫu nhiên thì R = {vn(index[RANDOM], 3)}. R càng cao mạng càng bền.")
        plot(viz.removal_figure(curves, n), "plot_robust")


# ------------------------------------------------------------------ ghép các trang
# moi trang la mot fragment: doi lua chon o trang nao thi chi trang do chay lai
for tab, show in zip(st.tabs(["Mạng lưới", "Tìm đường nối", "Cộng đồng", "Xếp hạng ảnh hưởng", "Mô phỏng"]),
                     [show_net, show_path, show_comm, show_rank, show_sim]):
    with tab:
        show()
