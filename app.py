"""Giao diện web của dự án. Chạy:  streamlit run app.py

Bảy trang: mạng lưới, tìm đường nối hai người, cộng đồng (Louvain), xếp hạng và so sánh độ đo,
hồ sơ một người, mô phỏng (lan truyền tin, gợi ý kết bạn, độ bền), so sánh các thuật toán.
Mọi thuật toán lấy từ src/sna; phần vẽ hình nằm trong web/viz.py.
"""

import base64
import random
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from sna.centrality import betweenness_centrality, closeness_centrality, degree_centrality  # noqa: E402
from sna.compare import overlap, rank_of, ranking, spearman  # noqa: E402
from sna.graph import Graph  # noqa: E402
from sna.io import load_graph, read_edges  # noqa: E402
from sna.labelprop import label_propagation  # noqa: E402
from sna.linkpred import adamic_adar, common_neighbors, jaccard, suggest  # noqa: E402
from sna.louvain import louvain, modularity  # noqa: E402
from sna.pagerank import pagerank  # noqa: E402
from sna.robustness import largest_component_curve, robustness_index  # noqa: E402
from sna.spread import average_spread, cascade, random_spread  # noqa: E402
from sna.stats import summary  # noqa: E402
from sna.traversal import bfs_distances, shortest_path  # noqa: E402
from web import compare, compare_apps, overview, viz  # noqa: E402

DATA = ROOT / "data"
KARATE = "Karate Club (34 người)"
FACEBOOK = "Facebook (4.039 người)"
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
# tren dien thoai: hinh mang thap hon va nut nho hon de khong de len nhau
PHONE = "Mobi" in (st.context.headers.get("User-Agent") or "")
SLOW = 1500   # tu so nguoi nay, Closeness va Betweenness mat tu vai giay toi vai phut


# mau nen sang -> mau tuong ung tren thanh ben xanh dam
NIGHT = {"#ffffff": "#39456b", "#eef0f7": "#1b2236", "#dce2ef": "#141a2b", "#cdd5e8": "#121727", "#dbe1ef": "#27314e"}


def svg_uri(name, night=False):
    svg = (ROOT / "web" / "static" / name).read_text(encoding="utf-8")
    if night:
        for light, dark in NIGHT.items():
            svg = svg.replace(light, dark)
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


# chu HUST chim duoi nen; thanh ben co them duong vi mach o phia tren va phia duoi
BACKGROUND = {"HUST_SANG": svg_uri("hust.svg"), "HUST_TOI": svg_uri("hust.svg", night=True),
              "MACH_TOI": svg_uri("mach.svg", night=True)}


st.set_page_config(page_title="Phân tích mạng xã hội", page_icon=":material/hub:", layout="wide")
CSS = """<style>
    .block-container { padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1280px; }
    [class*="st-key-card"] { background: #ffffff; border: 1px solid #dfe3ee; border-radius: 14px;
        padding: 18px 20px 14px; box-shadow: 0 1px 2px rgba(27,34,54,.05), 0 8px 24px rgba(27,34,54,.08); }
    [class*="st-key-card"] h3 { margin: 0 0 2px; padding: 0; }
    [data-testid="stMarkdownContainer"] p.card-note { color: #5d6680; font-size: .85rem; margin: -2px 0 8px; }
    [class*="st-key-stat"] { background: #262f48; border: 1px solid #323c5a; border-radius: 10px; padding: 8px 10px 6px; }
    [class*="st-key-stat"] [data-testid="stMetricLabel"] p { font-size: .77rem; color: #a9b2cc; }
    [class*="st-key-stat"] [data-testid="stMetricValue"] { color: #ffffff; font-size: 1.4rem; font-weight: 600; }
    [class*="st-key-card_kpi"] [data-testid="stMetricValue"] { font-size: 1.9rem; font-weight: 600; }
    [data-testid="stSidebar"] { box-shadow: 4px 0 24px rgba(27,34,54,.18); }
    [data-testid="stSidebar"] h2 { font-size: 1rem; margin-top: .4rem; }
    .stTabs [role="tablist"] { gap: 4px; background: #e1e5f0; padding: 4px; border-radius: 12px; width: fit-content;
        max-width: 100%; overflow-x: auto; scrollbar-width: none; border: 0 !important; box-shadow: none !important; margin-bottom: 6px; }
    .stTabs [data-testid="stTab"] { height: 38px; flex-shrink: 0; padding: 0 16px; border-radius: 9px; font-weight: 500;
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
    .ms { font-family: "Material Symbols Rounded"; font-size: 1.15rem; line-height: 1; vertical-align: -3px;
        margin-right: 8px; color: #4357c6; font-weight: 400; }
    h1 [role="img"], h2 [role="img"], h3 [role="img"], [role="tab"] [role="img"], [data-testid="stMetricLabel"] [role="img"] {
        margin-right: 6px; font-size: 1.25em; vertical-align: -.22em !important; }
    h1 [role="img"], h3 [role="img"], [data-testid="stMetricLabel"] [role="img"], [role="tab"][aria-selected="true"] [role="img"] { color: #4357c6; }
    [data-testid="stSidebar"] h2 [role="img"] { color: #9aa8ff; }
    .tb-wrap { overflow-x: auto; border: 1px solid #dfe3ee; border-radius: 10px; margin-bottom: 14px; }
    .tb { width: 100%; border-collapse: collapse; margin: 0 !important; font-size: .88rem; color: #1b2236; }
    .tb tr, .tb th, .tb td { border: 0 !important; }
    .tb th { background: #f4f5fa; color: #5d6680; font-weight: 600; font-size: .78rem; text-align: left; padding: 9px 9px !important; white-space: nowrap; }
    .tb td { padding: 8px 9px !important; border-top: 1px solid #edeff5 !important; vertical-align: middle; }
    .tb tbody tr:hover { background: #f7f8fc; }
    .tb .num { text-align: right; font-variant-numeric: tabular-nums; }
    .tb .line { white-space: nowrap; }
    [class*="st-key-cmp_topic"] button[aria-checked="true"] {
        background: #4357c6 !important; border-color: #4357c6 !important; color: #ffffff !important; }
    .tb .mid { min-width: 150px; line-height: 1.45; }
    .lessons { margin: 0 0 10px; padding-left: 1.2rem; color: #1b2236; font-size: .93rem; line-height: 1.55; }
    .lessons li { margin-bottom: 6px; }
    .tb .wide { min-width: 260px; color: #4c5571; line-height: 1.5; }
    .rank { display: inline-flex; align-items: center; justify-content: center; width: 24px; height: 24px; border-radius: 50%;
        background: #eef0f7; color: #4c5571; font-size: .78rem; font-weight: 600; }
    .rank.top { background: #1b2236; color: #ffffff; }
    .meter { display: flex; align-items: center; gap: 8px; min-width: 110px; }
    .meter i { flex: 1; height: 6px; border-radius: 3px; background: #e8ebfa; overflow: hidden; }
    .meter i b { display: block; height: 100%; border-radius: 3px; background: #4357c6; }
    .meter span { font-variant-numeric: tabular-nums; min-width: 44px; text-align: right; }
    .tag { display: inline-flex; align-items: center; gap: 7px; white-space: nowrap; }
    .legend { display: flex; flex-wrap: wrap; gap: 6px 16px; align-items: center; font-size: .82rem; color: #5d6680; margin: 8px 0 14px; }
    .ramp { width: 90px; height: 8px; border-radius: 4px; background: linear-gradient(90deg, #dde1f6, #4357c6); display: inline-block; vertical-align: middle; margin: 0 6px; }
    .key { display: inline-block; width: 14px; height: 14px; border-radius: 2px; vertical-align: -2px; margin-right: 5px; background: #fff; }
    [class*="st-key-stat"] { position: relative; }
    [class*="st-key-stat"] [class*="st-key-why"] { position: absolute; top: 2px; right: 2px; width: auto !important; }
    [class*="st-key-why"] button { min-height: 0 !important; width: 24px; height: 26px; padding: 0 !important; color: #a9b2cc; }
    [class*="st-key-why"] button:hover { color: #ffb899; }
    .ex { color: #1b2236; font-size: .93rem; line-height: 1.55; }
    .ex p { margin: 0 0 10px; }
    .ex-title { font-weight: 600; font-size: 1.1rem; margin-bottom: 4px; }
    .ex figure { margin: 0; padding: 14px 12px 10px; background: #1b2236; border-radius: 10px; text-align: center; }
    .ex img { width: 100%; max-width: 280px; height: auto; }
    .ex figcaption { font-size: .8rem; color: #c3cae0; margin-top: 4px; }
    [class*="st-key-formula"] { background: #ffffff; border: 1px solid #dfe3ee; border-radius: 10px; padding: 10px 14px; }
    [class*="st-key-formula"] .katex-display { margin: 6px 0 8px; overflow-x: auto; overflow-y: hidden; padding: 2px 0; }
    [class*="st-key-formula"] [data-testid="stMarkdownContainer"] { margin-bottom: 0; }
    .ex-label { font-size: .8rem; font-weight: 600; color: #5d6680; }
    .ex-sub { font-size: .85rem; color: #4c5571; text-align: center; }
    .reading { font-size: .84rem; line-height: 1.55; color: #c3cae0; margin-top: 4px; }
    .reading b { color: #ffffff; }
    .guide { max-width: 620px; margin-top: 12px; background: #ffffff; border: 1px solid #dfe3ee; border-radius: 14px; padding: 18px 20px; line-height: 1.55; }
    .guide p { margin: 6px 0 12px; color: #4c5571; font-size: .92rem; }
    .guide .sample { font-family: monospace; padding: 10px 14px; background: #f4f5fa; border-radius: 8px; color: #1b2236; font-size: .88rem; }
    [data-testid="stSidebar"] code { background: #323c5a; color: #e9ecf5; }
    [data-testid="stMain"] [data-testid="stCaptionContainer"] { color: #4c5571; opacity: 1; }
    /* chu HUST chim o khoang trong ben phai tieu de */
    [data-testid="stMain"] { background: url("HUST_SANG") no-repeat right 24px top 24px / min(470px, calc(100vw - 1070px)); }
    [data-testid="stSidebar"] { background: url("HUST_TOI") no-repeat center bottom 12px / 210px,
        linear-gradient(transparent 30px, #1b2236 95px, #1b2236 calc(100% - 170px), transparent calc(100% - 90px)), url("MACH_TOI") #1b2236; }
    @media (max-width: 1240px) { [data-testid="stMain"] { background: none; } }
    @media (max-width: 640px) { .mx { min-width: 0; } .mx th { font-size: .56rem; } .mx-sub { font-size: .56rem; }
        .mx th:first-child { width: 68px; } .mx th.mx-row { padding: 0 4px; } .mx-cell { font-size: .84rem; }
        .tb.stack thead { display: none; }
        .tb.stack tr { display: block; padding: 10px 12px; border-bottom: 1px solid #dfe3ee !important; }
        .tb.stack tr:last-child { border-bottom: 0 !important; }
        .tb.stack td { display: block; padding: 3px 0 !important; border: 0 !important; }
        .tb.stack td.mid::before { content: attr(data-label) ": "; color: #5d6680; font-weight: 600; font-size: .8rem; } }
    </style>"""
for name, uri in BACKGROUND.items():
    CSS = CSS.replace(name, uri)
st.markdown(CSS, unsafe_allow_html=True)


def card(key, title=None, note=None, icon=None):
    """Khối trắng có bóng; dùng với `with card("ten"):`. icon là tên biểu tượng Material."""
    box = st.container(key=f"card_{key}")
    if title:
        box.subheader(f":material/{icon}: {title}" if icon else title, anchor=False)
    if note:
        box.markdown(f'<p class="card-note">{note}</p>', unsafe_allow_html=True)
    return box


def note(html):
    st.markdown(f'<div class="note"><span class="ms" aria-hidden="true">lightbulb</span>{html}</div>', unsafe_allow_html=True)


def table(head, rows, stack=False):
    """Bảng dùng chung. head: danh sách (tên cột, lớp CSS); ô là HTML nên tên người phải qua escape trước.

    stack: bảng nhiều chữ, trên điện thoại mỗi dòng thành một khối, tên cột đứng trước từng ô.
    """
    def label(name):
        return f' data-label="{name}"' if stack else ""

    th = "".join(f'<th class="{cls}">{name}</th>' for name, cls in head)
    body = "".join("<tr>" + "".join(f'<td class="{cls}"{label(name)}>{cell}</td>' for (name, cls), cell in zip(head, row)) + "</tr>" for row in rows)
    st.markdown(f'<div class="tb-wrap"><table class="tb{" stack" if stack else ""}"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>',
                unsafe_allow_html=True)


def rank_badge(i):
    return f'<span class="rank{" top" if i <= 3 else ""}">{i}</span>'


def meter(value, top, text):
    """Thanh nhỏ trong ô bảng, dài theo tỉ lệ so với giá trị lớn nhất."""
    return f'<div class="meter"><i><b style="width:{100 * value / (top or 1):.0f}%"></b></i><span>{text}</span></div>'


def tag(u, comm):
    """Chấm màu và số thứ tự cộng đồng của người u."""
    color = viz.community_colors(comm)[comm[u]]
    return f'<span class="tag"><span class="dot" style="background:{color}"></span>{viz.community_number(comm)[comm[u]]}</span>'


def vn(x, digits=0):
    """Số kiểu Việt Nam: 4.039 và 0,416."""
    return f"{x:,.{digits}f}".translate(str.maketrans(",.", ".,"))


def plot(fig, key, network=False):
    # chi hinh mang moi can phong to va keo; bieu do so lieu an thanh cong cu cho gon
    st.plotly_chart(fig, width="stretch", theme=None, key=key,
                    config={"scrollZoom": network, "displayModeBar": None if network else False, "displaylogo": False,
                            "modeBarButtonsToRemove": ["select2d", "lasso2d"]})


# ------------------------------------------------------------------ dữ liệu và tính toán (có cache)
# max_entries: chi giu vai mang gan nhat, tranh day bo nho khi nhieu nguoi cung mo trang
def subgraph_first(edges, k):
    # do thi con gom k nguoi dau tien (ten 0..k-1) va cac canh giua ho, giong scripts/benchmark.py
    g = Graph()
    for v in range(k):
        g.add_vertex(str(v))
    for a, b in edges:
        if int(a) < k and int(b) < k:
            g.add_edge(a, b)
    return g


@st.cache_resource(show_spinner="Đang đọc dữ liệu…", max_entries=8)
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
    # PowerShell và Excel trên Windows hay lưu tệp chữ dạng UTF-16
    encoding = "utf-16" if content[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
    for line in content.decode(encoding, errors="replace").splitlines():
        parts = line.replace(",", " ").replace(";", " ").split()
        if len(parts) >= 2 and not line.startswith("#"):
            g.add_edge(parts[0], parts[1])
    return g, None


@st.cache_data(show_spinner="Đang tính độ đo…", max_entries=32)
def measure(key, name, _g):
    return MEASURES[name](_g)


@st.cache_data(show_spinner="Đang chạy Louvain…", max_entries=8)
def communities(key, _g):
    comm = louvain(_g)
    return comm, modularity(_g, comm)


@st.cache_data(show_spinner="Đang chạy lan truyền nhãn…", max_entries=8)
def label_runs(key, _g, runs=5):
    found = [label_propagation(_g, random.Random(seed)) for seed in range(runs)]
    return [(comm, modularity(_g, comm)) for comm in found]


@st.cache_data(max_entries=1)
def measured():
    return compare.load()


@st.cache_data(max_entries=1)
def measured_apps():
    return compare_apps.load()


@st.cache_data(show_spinner="Đang tính bố cục…", max_entries=8)
def positions(key, _g):
    return viz.layout(_g)


@st.cache_data(show_spinner="Đang mô phỏng lan truyền…", max_entries=64)
def spread_means(key, names, k, p, runs, _g):
    means = {SHORT[m][0]: average_spread(_g, ranking(measure(key, m, _g))[:k], p, runs) for m in names}
    means[RANDOM] = random_spread(_g, k, p, runs)
    return means


@st.cache_data(show_spinner="Đang thử xoá dần từng người…", max_entries=8)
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


UPLOAD_GUIDE = """<div class="guide"><b>Chọn một tệp ở thanh bên trái để bắt đầu</b>
<p>Tệp chữ (.txt, .csv, .edges), mỗi dòng là một quan hệ giữa hai người. Tên có thể là số hoặc chữ không có dấu cách;
hai tên cách nhau bằng dấu cách, dấu phẩy hoặc dấu chấm phẩy. Dòng bắt đầu bằng # được bỏ qua.</p>
<div class="sample">An Bình<br>Bình Chi<br>Chi An</div></div>"""


def matrix_html(values, fmt, symbol):
    """Ma trận đối xứng dạng ô màu: đậm = giống nhau; viền mực cặp giống nhất, viền san hô cặp khác nhất."""
    names = list(MEASURES)
    pairs = [(round(values[a][b], 6), a, b) for i, a in enumerate(names) for b in names[i + 1:]]
    hi, lo = max(p[0] for p in pairs), min(p[0] for p in pairs)
    hi_pairs = [(a, b) for v, a, b in pairs if v == hi]          # co the nhieu cap cung bang nhau
    lo_pairs = [(a, b) for v, a, b in pairs if v == lo] if lo < hi else []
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
            cls = "mx-cell" + (" mx-hi" if (a, b) in hi_pairs or (b, a) in hi_pairs else
                               " mx-lo" if (a, b) in lo_pairs or (b, a) in lo_pairs else "")
            cells.append(f'<td><span class="{cls}" style="background:{mix("#f1f2fb", "#4357c6", .15 + .85 * t)};'
                         f'color:{"#fff" if t > .55 else "#1b2236"}">{fmt.format(v).replace(".", ",")}</span></td>')
        rows.append(f'<tr><th class="mx-row">{SHORT[a][0]}<span class="mx-sub">{SHORT[a][1][:-1]}</span></th>{"".join(cells)}</tr>')

    def say(found, value, what):
        who = " và ".join(f"<b>{SHORT[x][0]}</b>" for x in found[0]) if len(found) == 1 else f"<b>{len(found)} cặp</b> cùng"
        return f'{who} {what} nhất ({symbol} = {fmt.format(value).replace(".", ",")})'

    text = say(hi_pairs, hi, "giống nhau")
    if lo_pairs:
        text += "; " + say(lo_pairs, lo, "khác nhau nhiều")
    html = f'<div class="mx-wrap"><table class="mx"><thead><tr><th></th>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
    return text + ".", html


# ------------------------------------------------------------------ thanh bên
st.title(":material/hub: Phân tích mạng xã hội và phát hiện cộng đồng", anchor=False)
st.caption("Mỗi người là một nút, mỗi quan hệ bạn bè là một cạnh. Màu nút là cộng đồng do Louvain tìm ra (riêng hình lan truyền tô theo đợt biết tin).")

guide = st.container()                       # cho hien huong dan khi chua chon tep
with st.sidebar:
    st.header(":material/database: Dữ liệu", anchor=False)
    choice = st.selectbox("Bộ dữ liệu", [KARATE, FACEBOOK, UPLOAD], key="dataset")
    if choice == FACEBOOK:
        k = st.select_slider("Số người lấy từ mạng Facebook", [100, 250, 500, 1000, 2000, 4039], value=500, key="fb_k",
                             help="Lấy k người đầu tiên và các quan hệ giữa họ. Mạng càng lớn thì tính và vẽ càng lâu.")
        g, truth = load_data(FACEBOOK, k)
        key = f"fb{k}"
    elif choice == UPLOAD:
        up = st.file_uploader("Tệp danh sách cạnh (mỗi dòng: `a b`, `a,b` hoặc `a;b`)", type=["txt", "csv", "edges"], key="upload")
        if up is None:
            guide.markdown(UPLOAD_GUIDE, unsafe_allow_html=True)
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


@st.dialog("Con số này nghĩa là gì?", icon=":material/help:")
def show_help(label, title):
    star = g.name_of[max(range(n), key=g.degree)]
    meaning, formula, symbols, here, result = overview.explain(label, info, star, vn)
    st.html(overview.intro_html(label, title, meaning))
    for name, tex, text in [("Cách tính", formula, symbols), ("Mạng đang xem", here, result)]:
        with st.container(key=f"formula_{name}", gap=None):
            st.html(f'<div class="ex-label">{name}</div>')
            st.latex(tex)
            st.html(f'<div class="ex-sub">{text}</div>')


@st.fragment   # bam (?) chi chay lai phan nay, khong tinh lai ca trang
def show_overview():
    # (nhãn trên thẻ, tên đầy đủ, giá trị)
    stats = [("Số người", "Số người", vn(info["n"])), ("Số quan hệ", "Số quan hệ", vn(info["m"])),
             ("Bạn TB", "Số bạn trung bình", vn(info["avg_degree"], 1)), ("Bạn tối đa", "Số bạn nhiều nhất", vn(info["max_degree"])),
             ("Thành phần", "Thành phần liên thông", vn(info["components"])), ("Mật độ", "Mật độ của mạng", vn(info["density"], 3))]
    for row in range(0, len(stats), 2):
        for col, (label, title, value) in zip(st.columns(2, gap="small"), stats[row:row + 2]):
            with col.container(key=f"stat_{label}"):
                st.metric(label, value)
                if st.button(":material/help:", type="tertiary", help=f"Giải thích: {title}", key=f"why_{label}"):
                    show_help(label, title)
    st.markdown(f'<div class="reading">{overview.reading(info, vn)}</div>', unsafe_allow_html=True)


with st.sidebar:
    st.header(":material/monitoring: Tổng quan mạng", anchor=False)
    show_overview()

if n > SLOW:
    st.warning(f"Mạng có {vn(n)} người: Closeness và Betweenness có thể mất vài phút ở lần tính đầu.")

comm, q = communities(key, g)
pos = positions(key, g)
groups = viz.groups_of(comm)
people = sorted(g.name_of, key=lambda s: (0, int(s), "") if s.isdigit() else (1, 0, s))

# ------------------------------------------------------------------ 1. mạng lưới
@st.fragment
def show_net():
    with card("net_controls"):
        c1, c2, c3 = st.columns(3, vertical_alignment="center")
        color_comm = c1.toggle("Tô màu cộng đồng", value=True, key="color_comm")
        size_by = c2.selectbox("Kích thước nút theo", ["Đồng đều"] + list(MEASURES), key="size_by")
        label_mode = c3.selectbox("Nhãn nút", ["Tự động", "Tất cả", "Không"], key="label_mode")
    scores = None if size_by == "Đồng đều" else measure(key, size_by, g)
    title = "Dữ liệu tải lên" if choice == UPLOAD else choice.split(" (")[0]
    with card("net", f"{title} – {vn(n)} người",
              "Rê chuột vào nút để xem thông tin, cuộn để phóng to, kéo để di chuyển, bấm chú giải để ẩn/hiện cộng đồng.", icon="hub"):
        plot(viz.network_figure(g, pos, comm if color_comm else None, scores, SHORT.get(size_by, [""])[0],
                                phone=PHONE, labels={"Tự động": "auto", "Tất cả": "all", "Không": "none"}[label_mode]), "plot_net", network=True)
    with card("degree", "Phân bố số bạn", "Số người theo số bạn; đuôi dài bên phải là vài người có rất nhiều quan hệ.", icon="bar_chart"):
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
            with card("path", f"Đường nối người {src} và người {dst}", icon="route"):
                note(f"Đường ngắn nhất dài <b>{len(path) - 1}</b> bước" +
                     (f", qua <b>{len(path) - 2}</b> người trung gian." if len(path) > 2 else ": hai người là bạn của nhau."))
                st.markdown(chain_html(g, path, comm), unsafe_allow_html=True)
                plot(viz.network_figure(g, pos, comm, path=path, phone=PHONE), "plot_path", network=True)
    dist = bfs_distances(g, s)
    far = max(dist)
    with card("reach", f"Từ người {src} đi được tới bao nhiêu người?", "Số người cách đúng 1, 2, 3… bước (bạn, bạn của bạn…), tính bằng BFS.", icon="social_distance"):
        counts = [sum(1 for d in dist if d == step) for step in range(1, far + 1)]
        unreachable = sum(1 for d in dist if d == -1)
        msg = f"Xa nhất là <b>{far}</b> bước; trong 2 bước đã chạm tới <b>{vn(sum(counts[:2]))}</b> người."
        if unreachable:
            msg += f" Có <b>{vn(unreachable)}</b> người không có đường nối tới người này."
        note(msg)
        if counts:
            plot(viz.reach_figure(counts, n), "plot_reach")

# ------------------------------------------------------------------ 3. cộng đồng
@st.fragment
def show_comm():
    pr = measure(key, "PageRank (ảnh hưởng)", g)
    m1, m2, m3 = st.columns(3)
    with m1.container(key="card_kpi_groups"):
        st.metric(":material/groups: Số cộng đồng", len(groups))
    with m2.container(key="card_kpi_q"):
        st.metric(":material/donut_small: Modularity Q", vn(q, 4), help="Càng gần 1, các cộng đồng càng tách bạch")
    with m3.container(key="card_kpi_truth"):
        if truth:
            right = accuracy(comm, truth)
            st.metric(":material/task_alt: Xếp đúng nhóm thật", f"{right}/{n}", help="Mỗi cộng đồng ghép với phe thật chiếm đa số trong nó")
        else:
            st.metric(":material/diversity_3: Cộng đồng lớn nhất", f"{vn(len(groups[0]))} người")
    with card("comm", "Các cộng đồng tìm được", "Thuật toán Louvain, tối ưu modularity.", icon="groups"):
        plot(viz.network_figure(g, pos, comm, phone=PHONE), "plot_comm", network=True)
    with card("comm_size", "Số người từng cộng đồng", "Xếp từ đông nhất; màu khớp với hình mạng ở trên.", icon="bar_chart"):
        plot(viz.community_figure(comm), "plot_comm_size")
    with card("comm_table", "Thành viên từng cộng đồng", "Người ảnh hưởng nhất = PageRank cao nhất trong nhóm.", icon="table_rows"):
        rows = []
        for members in groups:
            lead = max(members, key=lambda u: pr[u])
            shown = ", ".join(escape(g.name_of[u]) for u in sorted(members, key=lambda u: -g.degree(u))[:40])
            rows.append([tag(lead, comm), vn(len(members)), f"<b>{escape(g.name_of[lead])}</b>",
                         shown + (" …" if len(members) > 40 else "")])
        table([("Cộng đồng", ""), ("Số người", "num"), ("Ảnh hưởng nhất", ""), ("Thành viên (nhiều bạn trước)", "wide")], rows)

# ------------------------------------------------------------------ 4. xếp hạng
@st.fragment
def show_rank():
    with card("rank_controls"):
        c1, c2 = st.columns(2)
        measure_name = c1.selectbox("Độ đo", list(MEASURES), index=3, key="measure")
        k = c2.slider("Số người hiển thị (top k)", 5, 20, 10, key="topk") if n > 5 else n
    scores = measure(key, measure_name, g)
    order = ranking(scores)[:k]
    left, right = st.columns([4, 3])
    with left:
        with card("rank_chart", f"Top {k} theo {SHORT[measure_name][0]}", "Màu thanh là cộng đồng của người đó.", icon="leaderboard"):
            plot(viz.ranking_figure(g, scores, order, comm, SHORT[measure_name][0]), "plot_rank")
    with right:
        with card("rank_table", "Bảng xếp hạng", icon="format_list_numbered"):
            table([("Hạng", ""), ("Người", ""), ("Số bạn", "num"), ("Điểm", "num"), ("Nhóm", "")],
                  [[rank_badge(i + 1), f"<b>{escape(g.name_of[u])}</b>", vn(g.degree(u)), vn(scores[u], 4), tag(u, comm)]
                   for i, u in enumerate(order)])

    if n > SLOW and not st.toggle("Tính đủ 4 độ đo để so sánh (mạng lớn, có thể mất vài phút)", key="compare_big"):
        return
    all_scores = {name: measure(key, name, g) for name in MEASURES}
    with card("compare", "Các độ đo có đồng ý với nhau không?",
              "Spearman so cả bảng xếp hạng (1 = giống hệt); tỉ lệ trùng chỉ nhìn nhóm đứng đầu.", icon="compare_arrows"):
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

    with card("leader", "Người nhiều bạn nhất có phải người ảnh hưởng nhất?", icon="workspace_premium"):
        lead = ranking(all_scores["Degree (số bạn)"])[0]
        ranks = {name: rank_of(all_scores[name], lead) for name in MEASURES}
        tops = {name: ranking(all_scores[name])[0] for name in MEASURES}
        worst = max(ranks.values())
        verdict = ("đứng đầu mọi độ đo" if worst == 1 else
                   f"luôn nằm trong top {worst}" if worst <= 3 else f"có độ đo xếp người này tới hạng {worst}")
        note(f"Người <b>{escape(g.name_of[lead])}</b> có nhiều bạn nhất ({g.degree(lead)} bạn) và {verdict}.")
        table([("Độ đo", ""), (f"Hạng của người {escape(g.name_of[lead])}", ""), ("Người đứng đầu", ""), ("Số bạn của người đứng đầu", "num")],
              [[f"<b>{SHORT[name][0]}</b>", rank_badge(ranks[name]), escape(g.name_of[tops[name]]), vn(g.degree(tops[name]))]
               for name in MEASURES])

# ------------------------------------------------------------------ 5. hồ sơ một người
@st.fragment
def show_person():
    # mang lon: chi xep hang theo Degree va PageRank, giong trang mo phong
    usable = [m for m in MEASURES if n <= SLOW or m.startswith(("Degree", "PageRank"))]
    star = g.name_of[max(range(n), key=g.degree)]
    with card("person_controls"):
        who = st.selectbox("Chọn một người (gõ tên để tìm)", people, index=people.index(star), key=f"person_{key}")
    u = g.id_of[who]
    friends = g.adj[u]
    members = next(m for m in groups if u in m)
    number = viz.community_number(comm)[comm[u]]
    scores = {name: measure(key, name, g) for name in usable}
    ranks = {name: rank_of(scores[name], u) for name in usable}
    outside = [v for v in friends if comm[v] != comm[u]]

    m1, m2, m3 = st.columns(3)
    with m1.container(key="card_kpi_friends"):
        st.metric(":material/group: Số bạn", vn(len(friends)))
    with m2.container(key="card_kpi_member"):
        st.metric(f":material/groups: Cỡ cộng đồng {number}", vn(len(members)))
    with m3.container(key="card_kpi_outside"):
        st.metric(":material/share: Ngoài nhóm", f"{vn(len(outside))}/{vn(len(friends))}",
                  help="Số bạn thuộc cộng đồng khác. Càng nhiều thì càng giống người làm cầu nối")

    left, right = st.columns([3, 4])
    with left:
        with card("person_rank", "Thứ hạng trong mạng", f"So với {vn(n)} người, hạng 1 là cao nhất.", icon="leaderboard"):
            best = min(ranks, key=lambda name: ranks[name])
            note(f"Xếp cao nhất theo <b>{SHORT[best][0]}</b>: hạng {vn(ranks[best])} trên {vn(n)} người.")
            table([("Độ đo", ""), ("Hạng", "num"), ("Điểm", "num")],
                  [[f"<b>{SHORT[name][0]}</b> <span class='mx-sub'>{SHORT[name][1][:-1]}</span>",
                    f"<b>{vn(ranks[name])}</b>", vn(scores[name][u], 4)] for name in usable])
    with right:
        with card("person_friends", "Bạn bè", "Nhiều bạn nhất đứng trước, tối đa 8 người.", icon="group"):
            shown = sorted(friends, key=lambda v: (-g.degree(v), v))[:8]
            if shown:
                table([("Người", ""), ("Số bạn", ""), ("Bạn chung", "num"), ("Cộng đồng", "")],
                      [[f"<b>{escape(g.name_of[v])}</b>", meter(g.degree(v), g.degree(shown[0]), vn(g.degree(v))),
                        common_neighbors(g, u, v), tag(v, comm)] for v in shown])
            else:
                st.info("Người này chưa có bạn nào trong mạng.")
    with card("person_net", f"Người {who} và bạn bè trong mạng", "Màu là cộng đồng của từng người bạn; người chưa quen để xám.", icon="hub"):
        plot(viz.person_figure(g, pos, comm, u, phone=PHONE), "plot_person", network=True)
    with card("person_suggest", "Có thể sẽ kết bạn với", "Điểm Adamic–Adar cao nhất; xem thêm cách chấm khác ở trang Mô phỏng.", icon="person_add"):
        found = suggest(g, u, adamic_adar, 5)
        if found:
            table([("Hạng", ""), ("Người", ""), ("Điểm", ""), ("Bạn chung", "num"), ("Cộng đồng", "")],
                  [[rank_badge(i + 1), f"<b>{escape(g.name_of[v])}</b>", meter(x, found[0][1], vn(x, 3)),
                    common_neighbors(g, u, v), tag(v, comm)] for i, (v, x) in enumerate(found)])
        else:
            st.info(f"Không có ai vừa chưa quen người {who} vừa có bạn chung với người này.")

# ------------------------------------------------------------------ 6. mô phỏng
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
              "Một lần mô phỏng Independent Cascade: người vừa biết tin kể cho từng bạn đúng một lần, thành công với xác suất p.", icon="campaign"):
        # moi lan bam la mot hat giong moi; giu nguyen khi chi doi lua chon khac
        turn = st.session_state.get("turn", 0) + st.button("Mô phỏng lại", icon=":material/refresh:", key="again")
        st.session_state["turn"] = turn
        rounds = cascade(g, ranking(measure(key, seed_by, g))[:seeds_k], p, random.Random(42 + turn))
        note(f"Lần này <b>{vn(sum(map(len, rounds)))}</b> trên {vn(n)} người biết tin sau <b>{len(rounds) - 1}</b> đợt kể.")
        plot(viz.spread_figure(g, pos, rounds, phone=PHONE), "plot_spread", network=True)
        if len(rounds) > 2:
            st.markdown('<div class="mx-title">Số người biết tin sau mỗi đợt</div>', unsafe_allow_html=True)
            plot(viz.growth_figure(rounds, n), "plot_growth")
    with card("spread_compare", "Nên bắt đầu từ ai?",
              "Số người biết tin trung bình qua nhiều lần mô phỏng, theo cách chọn người khởi đầu.", icon="rocket_launch"):
        means = spread_means(key, usable, seeds_k, p, 200 if n <= SLOW else 50, g)
        top = vn(max(means.values()), 1)
        best = [name for name in means if vn(means[name], 1) == top]
        if RANDOM not in best:
            note(f"Tốt nhất là chọn theo <b>{', '.join(best)}</b>: tin tới trung bình <b>{top}</b> người, "
                 f"gấp {vn(max(means.values()) / means[RANDOM], 1)} lần chọn ngẫu nhiên.")
        plot(viz.bar_figure(means, "người biết tin"), "plot_spread_compare")

    with card("suggest", "Gợi ý kết bạn", "Những người chưa quen nhưng có bạn chung, điểm cao đứng trước.", icon="person_add"):
        c1, c2 = st.columns(2)
        who = c1.selectbox("Gợi ý cho", people, key="who")
        by = c2.selectbox("Cách chấm điểm", list(LINK_SCORES), key="link_score")
        u = g.id_of[who]
        found = suggest(g, u, LINK_SCORES[by], 10)
        rows = [[rank_badge(i + 1), f"<b>{escape(g.name_of[v])}</b>", meter(x, found[0][1], vn(x, 0 if by == "Số bạn chung" else 3)),
                 common_neighbors(g, u, v), tag(v, comm)] for i, (v, x) in enumerate(found)]
        if rows:
            table([("Hạng", ""), ("Người", ""), ("Điểm", ""), ("Bạn chung", "num"), ("Cộng đồng", "")], rows)
        else:
            st.info(f"Không có ai vừa chưa quen người {who} vừa có bạn chung với người này.")

    with card("robust", "Mạng bền tới đâu khi mất dần người?",
              "Cỡ nhóm liên thông lớn nhất còn lại khi xoá người theo từng thứ tự; đường rơi nhanh là mạng dễ vỡ.", icon="shield"):
        curves = removal_curves(key, usable, g)
        index = {name: robustness_index(c) for name, c in curves.items()}
        weak = min(index, key=lambda name: index[name])
        note(f"Mạng vỡ nhanh nhất khi xoá theo <b>{weak}</b> (R = {vn(index[weak], 3)}); "
             f"xoá ngẫu nhiên thì R = {vn(index[RANDOM], 3)}. R càng cao mạng càng bền.")
        plot(viz.removal_figure(curves, n), "plot_robust")


# ------------------------------------------------------------------ 7. so sánh thuật toán
TOPICS = ["Chọn thuật toán nào?", "Tìm cộng đồng", "Đo ảnh hưởng", "Gợi ý kết bạn", "Với mạng xã hội lớn"]


def text_table(head, rows):
    table([(name, "" if i == 0 else "mid") for i, name in enumerate(head)],
          [[f"<b>{row[0]}</b>", *row[1:]] for row in rows], stack=True)


def verdict_cards(name, methods, lessons):
    with card(f"{name}_methods", "Mạnh, yếu và hợp khi nào", icon="balance"):
        text_table(compare.METHOD_HEAD, methods)
    with card(f"{name}_lessons", "Rút ra", icon="lightbulb"):
        st.markdown('<ul class="lessons">' + "".join(f"<li>{x}</li>" for x in lessons) + "</ul>", unsafe_allow_html=True)


def compare_communities(d):
    notes = compare.community_notes(d)
    both = (compare.LOUVAIN, compare.LABELS)
    left, right = st.columns(2)
    for col, kind, title, sub, x_title, name in [
            (left, "blur", "Khi các nhóm lẫn vào nhau", "Mạng tự tạo: 10 nhóm, mỗi nhóm 50 người.", "Tỉ lệ quan hệ nối ngẫu nhiên", "{:.0%}"),
            (right, "ring", "Khi có rất nhiều nhóm nhỏ", "Mạng tự tạo: các nhóm 5 người nối thành vòng.", "Số nhóm thật", "{}")]:
        with col, card(f"cmp_{kind}", title, sub, icon="science"):
            plot(viz.lines_figure([name.format(row["x"]) for row in d[kind]], {m: [row[m]["f1"] for row in d[kind]] for m in both},
                                  x_title, "Khớp nhóm thật (F1)", percent=True), f"plot_cmp_{kind}")
            note(notes[kind])
    with card("cmp_real", "Trên mạng thật", "Karate Club và com-DBLP có nhãn nhóm thật nên tính được độ khớp.", icon="public"):
        note(notes["real"])
        table([("Mạng", "line"), ("Thuật toán", "line"), ("Số cộng đồng", "num"), ("Modularity", "num"), ("Khớp nhóm thật", "num"), ("Đoán bừa", "num")],
              [[row["net"], f"<b>{row['method']}</b>", vn(row["groups"]), vn(row["q"], 3),
                *("–" if row[x] is None else vn(row[x], 3) for x in ("f1", "f1_random"))] for row in d["communities"]])
    with card("cmp_live", "Chạy thử trên mạng đang xem", "Louvain chạy một lần; lan truyền nhãn chạy 5 lần để thấy kết quả thay đổi.", icon="play_circle"):
        rows = [("Louvain", comm, q)] + [(f"Lan truyền nhãn, lần {i + 1}", c, x) for i, (c, x) in enumerate(label_runs(key, g))]
        head = [("Thuật toán", "line"), ("Số cộng đồng", "num"), ("Cộng đồng lớn nhất", "num"), ("Modularity", "num")]
        table(head + ([("Đúng nhóm thật", "num")] if truth else []),
              [[f"<b>{name}</b>", vn(len(set(c))), vn(len(viz.groups_of(c)[0])), vn(x, 3)] + ([f"{accuracy(c, truth)}/{n}"] if truth else [])
               for name, c, x in rows])
    verdict_cards("cmp_comm", compare.COMMUNITY_METHODS, compare.COMMUNITY_LESSONS)


def compare_influence(d):
    notes = compare.influence_notes(d)
    with card("cmp_fakes", "Độ đo nào dễ bị bạn ảo đánh lừa?",
              "Thêm bạn ảo cho 60 người bình thường ở mạng Facebook 500 người, lấy hạng ở giữa. Càng lên cao là hạng càng tốt.", icon="smart_toy"):
        plot(viz.lines_figure([str(row["count"]) for row in d["fakes"]], {m: [row[m] for row in d["fakes"]] for m in compare.MEASURES},
                              "Số bạn ảo thêm vào", "Hạng trong 500 người", reverse=True, height=340), "plot_cmp_fakes")
        note(notes["fakes"])
    with card("cmp_seeds", "Mỗi việc hợp với một độ đo", compare.INFLUENCE_CAPTION, icon="target"):
        note(notes["seeds"])
        table([(name, "num" if i else "") for i, name in enumerate(compare.INFLUENCE_HEAD)],
              [[f"<b>{row[0]}</b>", *row[1:]] for row in compare.INFLUENCE_RESULTS])
    verdict_cards("cmp_influence", compare.INFLUENCE_METHODS, compare.INFLUENCE_LESSONS)


def compare_links(d):
    with card("cmp_links", "Gợi ý 10 người thì trúng bao nhiêu?",
              "Giấu 10% số quan hệ rồi gợi ý. Trúng là có ít nhất một người bạn bị giấu nằm trong 10 gợi ý. Ít bạn là còn tối đa 5 bạn.", icon="person_search"):
        name = st.selectbox("Mạng", ["Facebook", "ego-Twitter", "com-DBLP"], key="cmp_net")
        plot(viz.hits_figure(compare.link(d, name, False)["hits"], compare.link(d, name, True)["hits"]), "plot_cmp_links")
        note(compare.link_note(d, name))
    verdict_cards("cmp_link", compare.LINK_METHODS, compare.LINK_LESSONS)


def number_table(head, rows, lines=1):
    table([(name, "line" if i < lines else "num") for i, name in enumerate(head)], [[f"<b>{row[0]}</b>", *row[1:]] for row in rows])


def compare_big(d):
    """Thuật toán của X, Pinterest, Facebook viết lại theo tài liệu công bố, chạy cùng dữ liệu với thuật toán của dự án."""
    notes = compare_apps.app_notes(d)
    with card("app_comm", "Tìm cộng đồng: thêm cách của X",
              "Khớp nhóm thật ở hai mạng có nhãn. com-Youtube có 1,13 triệu người, nhãn là nhóm do người dùng tự lập.", icon="groups"):
        nets = ("com-DBLP", "com-Youtube")
        plot(viz.hits_figure(*({m: compare_apps.comm(d, net, m)["f1"] for m in (compare_apps.LOUVAIN, compare_apps.LABELS, compare_apps.SIM)}
                               for net in nets), labels=nets, longest=50), "plot_app_comm")
        note(notes["communities"])
        number_table(compare_apps.COMMUNITY_HEAD, compare_apps.community_rows(d), 2)
    with card("app_influence", "Ai sẽ được đăng lại nhiều?",
              "Higgs Twitter, 456.626 tài khoản. Xếp hạng bằng dữ liệu trước ngày 4/7 hoặc 5/7/2012, xem 100 người đứng đầu nhận bao nhiêu phần trăm lượt đăng lại sau đó.", icon="repeat"):
        plot(viz.hits_figure(*({m: x["100"] for m, x in compare_apps.day(d, day).items()} for day in (4, 5)),
                             labels=("Đoán từ 4/7", "Đoán từ 5/7"), longest=48, digits=1), "plot_app_influence")
        note(notes["influence"])
    with card("app_follow", "Nên theo dõi ai?",
              "Higgs Twitter. Giấu 10% lượt theo dõi rồi gợi ý 10 người; ít bạn là còn theo dõi tối đa 5 người.", icon="person_add"):
        part = d["follow"]
        plot(viz.hits_figure({m: x["hit"] for m, x in part["all"].items()}, {m: x["hit"] for m, x in part["few"].items()}, longest=70), "plot_app_follow")
        note(notes["follow"])
    with card("app_friend", "Gợi ý kết bạn trên mạng 1,1 triệu người", "com-Youtube, 10 gợi ý cho mỗi người.", icon="speed"):
        number_table(compare_apps.SPEED_HEAD, compare_apps.hit_rows(d["friend"]))
        note(notes["friend"])
    with card("app_distance", "Hai người bất kỳ cách nhau bao xa?", "Số bước trung bình giữa hai người, tính bằng BFS và bằng cách của Facebook.", icon="social_distance"):
        number_table(compare_apps.DISTANCE_HEAD, compare_apps.distance_rows(d))
        note(notes["distance"])
    verdict_cards("app", compare_apps.APP_METHODS, compare_apps.APP_LESSONS)
    with card("cmp_big", "Khác nhau về cách thiết kế", compare.REAL_NOTE, icon="apartment"):
        text_table(compare.REAL_HEAD, compare.REAL)
    with card("app_limits", "Giới hạn của phần so sánh này", icon="info"):
        st.markdown('<ul class="lessons">' + "".join(f"<li>{x}</li>" for x in compare_apps.APP_LIMITS) + "</ul>", unsafe_allow_html=True)


@st.fragment
def show_compare():
    d = measured()
    with card("cmp_controls"):
        topic = st.segmented_control("Xem phần", TOPICS, default=TOPICS[0], required=True, key="cmp_topic")
    if topic == TOPICS[0]:
        with card("cmp_choices", "Chọn thuật toán nào?", "Không có thuật toán tốt nhất cho mọi việc; bảng này tóm tắt từ các thí nghiệm ở những phần bên cạnh.", icon="rule"):
            text_table(compare.CHOICES_HEAD, compare.choices(d) + compare_apps.choices(measured_apps()))
    elif topic == TOPICS[1]:
        compare_communities(d)
    elif topic == TOPICS[2]:
        compare_influence(d)
    elif topic == TOPICS[3]:
        compare_links(d)
    else:
        compare_big(measured_apps())


# ------------------------------------------------------------------ ghép các trang
# moi trang la mot fragment: doi lua chon o trang nao thi chi trang do chay lai
for tab, show in zip(st.tabs([":material/hub: Mạng lưới", ":material/route: Tìm đường nối", ":material/groups: Cộng đồng",
                              ":material/leaderboard: Xếp hạng", ":material/person: Hồ sơ", ":material/science: Mô phỏng",
                              ":material/balance: So sánh"]),
                     [show_net, show_path, show_comm, show_rank, show_person, show_sim, show_compare]):
    with tab:
        show()
