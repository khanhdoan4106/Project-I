"""Vẽ hình cho giao diện web: bố cục mạng, đồ thị tương tác, biểu đồ xếp hạng.

Chỉ phục vụ phần hiển thị; mọi thuật toán phân tích nằm trong src/sna.
Đỉnh được đánh chỉ số 0..n-1 giống Graph; tên hiển thị lấy từ g.name_of.
"""

import numpy as np
import plotly.graph_objects as go

# 8 màu dễ phân biệt (kể cả với người mù màu); cộng đồng thứ 9 trở đi gộp vào màu xám "Khác"
CATEGORICAL = ["#4357c6", "#e4683f", "#1a9c8c", "#873747", "#2e8fd6", "#c48a00", "#a34fb0", "#4f9a2f"]
OTHER = "#9aa1b5"
# mau rieng cua tung cach xep hang, giu nguyen o moi bieu do du mang lon hay nho
MEASURE_COLORS = {"Degree": "#4357c6", "Closeness": "#e4683f", "Betweenness": "#1a9c8c", "PageRank": "#873747"}
METHOD_COLORS = {"Louvain": "#4357c6", "Lan truyền nhãn": "#e4683f", **MEASURE_COLORS}
WAVES = ["#26357f", "#4357c6", "#6d7edb"]       # dot 1, 2, 3: cang som cang dam
LATE = "#98a4ea"
SURFACE = "#ffffff"
INK = "#1b2236"
INK_2 = "#5d6680"
EDGE = "#c3c8d6"
GRID = "#e6e9f1"
FONT = "Be Vietnam Pro, DejaVu Sans, sans-serif"


def layout(g, seed=42, iters=80):
    """Toạ độ 2D cho từng đỉnh bằng Fruchterman–Reingold (numpy, tính theo khối để đỡ tốn bộ nhớ)."""
    n = g.num_vertices()
    if n == 0:
        return np.zeros((0, 2))
    rng = np.random.default_rng(seed)
    pos = rng.random((n, 2))
    src = np.array([u for u in range(n) for v in g.adj[u] if u < v], dtype=int)
    dst = np.array([v for u in range(n) for v in g.adj[u] if u < v], dtype=int)
    k = 1.0 / np.sqrt(n)                        # khoang cach ly tuong giua hai dinh
    t = 0.1                                     # "nhiet do": buoc di chuyen toi da
    sample = min(n, 400)                        # mang lon: moi vong chi day voi 400 dinh ngau nhien
    block = max(1, 2_000_000 // sample)
    for _ in range(iters):
        disp = np.zeros((n, 2))
        others = pos if sample == n else pos[rng.choice(n, sample, replace=False)]
        scale = n / sample                      # bu lai phan dinh khong duoc lay mau
        for a in range(0, n, block):            # luc day giua cac cap dinh
            d = pos[a:a + block, None, :] - others[None, :, :]
            dist2 = np.maximum((d ** 2).sum(-1), 1e-6)
            disp[a:a + block] += scale * (d * (k * k / dist2)[..., None]).sum(1)
        if len(src):                            # luc hut theo canh
            d = pos[src] - pos[dst]
            dist = np.maximum(np.sqrt((d ** 2).sum(-1)), 1e-6)
            f = d * (dist / k)[:, None]
            np.add.at(disp, src, -f)
            np.add.at(disp, dst, f)
        length = np.maximum(np.sqrt((disp ** 2).sum(-1)), 1e-9)
        pos += disp / length[:, None] * np.minimum(length, t)[:, None]
        t *= 0.95
    pos -= pos.mean(0)
    if n > 1:                                   # xoay cho chieu dai nhat nam ngang, vua khung hinh rong
        _, _, vt = np.linalg.svd(pos, full_matrices=False)
        pos = pos @ vt.T
    return pos / (np.abs(pos).max() or 1.0)


def groups_of(comm):
    """Danh sách cộng đồng (mỗi cộng đồng là list đỉnh), đông nhất đứng trước."""
    by = {}
    for u, c in enumerate(comm):
        by.setdefault(c, []).append(u)
    return sorted(by.values(), key=lambda m: (-len(m), m[0]))


def community_colors(comm):
    """Mã cộng đồng -> màu, theo thứ tự đông người giảm dần."""
    return {comm[m[0]]: CATEGORICAL[i] if i < len(CATEGORICAL) else OTHER
            for i, m in enumerate(groups_of(comm))}


def community_number(comm):
    """Mã cộng đồng -> số thứ tự hiển thị (1 = đông nhất), khớp với chú giải trên hình."""
    return {comm[m[0]]: i + 1 for i, m in enumerate(groups_of(comm))}


def _edges(pos, pairs):
    xs, ys = [], []
    for u, v in pairs:
        xs += [pos[u, 0], pos[v, 0], None]
        ys += [pos[u, 1], pos[v, 1], None]
    return xs, ys


def network_figure(g, pos, comm=None, scores=None, score_label="Điểm", path=None,
                   labels="auto", phone=False):
    """Đồ thị mạng tương tác: rê chuột xem thông tin, cuộn để phóng to, bấm chú giải để ẩn/hiện cộng đồng."""
    n = g.num_vertices()
    big = n > 500
    Scatter = go.Scattergl if big else go.Scatter
    on_path = set(path or [])
    fig = go.Figure()

    # canh noi hai cong dong ve mau xam; canh trong cong dong mang mau cua cong dong do
    inside, across = {}, []
    for u in range(n):
        for v in g.adj[u]:
            if u < v:
                if comm is not None and comm[u] == comm[v]:
                    inside.setdefault(comm[u], []).append((u, v))
                else:
                    across.append((u, v))
    width = 0.4 if big else 0.7 if n > 80 else 1.3

    def draw_edges(pairs, color, opacity, group=None):
        xs, ys = _edges(pos, pairs)
        fig.add_trace(Scatter(x=xs, y=ys, mode="lines", line=dict(color=color, width=width), opacity=opacity,
                              hoverinfo="skip", showlegend=False, legendgroup=group))

    draw_edges(across, EDGE, 0.5 if big else 0.9)
    if scores:
        hi = max(scores) or 1.0
        lo_size, hi_size = (4, 22) if big else (8, 26) if phone else (12, 40)
        size = [lo_size + (hi_size - lo_size) * scores[u] / hi for u in range(n)]
    else:
        size = [(4 if big else 9 if n > 300 else 14 if n > 60 else 24) * (0.65 if phone else 1)] * n

    if comm is not None:
        colors, number = community_colors(comm), community_number(comm)
        groups = groups_of(comm)
        buckets = [(f"Cộng đồng {i + 1} ({len(m)} người)", colors[comm[m[0]]], m)
                   for i, m in enumerate(groups[:len(CATEGORICAL)])]
        rest = [u for m in groups[len(CATEGORICAL):] for u in m]
        if rest:
            buckets.append((f"Khác ({len(groups) - len(CATEGORICAL)} nhóm, {len(rest)} người)", OTHER, rest))
    else:
        number = None
        buckets = [("Người dùng", CATEGORICAL[0], list(range(n)))]

    if labels == "all" or (labels == "auto" and n <= 50):
        labeled = set(range(n))
    elif labels == "auto":
        labeled = set(on_path)
        if scores:
            labeled |= set(sorted(range(n), key=lambda u: -scores[u])[:8])
    else:
        labeled = set(on_path)

    if comm is not None:
        for name, color, members in buckets:
            pairs = [e for c in {comm[u] for u in members} for e in inside.get(c, [])]
            if pairs:
                draw_edges(pairs, color, 0.3 if big else 0.4, name)
    if path and len(path) > 1:
        xs, ys = _edges(pos, list(zip(path[:-1], path[1:])))
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=INK, width=4),
                                 hoverinfo="skip", showlegend=False))

    # nguoi tren duong noi ve sau cung de khong bi nut khac che
    layers = [(name, color, [u for u in members if u not in on_path], True) for name, color, members in buckets]
    layers += [(name, color, [u for u in members if u in on_path], on_path >= set(members)) for name, color, members in buckets]
    for name, color, members, legend in layers:
        if not members:
            continue
        hover = []
        for u in members:
            lines = [f"<b>{g.name_of[u]}</b>"]
            if number:
                lines.append(f"Cộng đồng {number[comm[u]]}")
            lines.append(f"Số bạn: {g.degree(u)}")
            if scores:
                lines.append(f"{score_label}: {scores[u]:.4f}".replace(".", ","))
            if u in on_path:
                lines.append("Nằm trên đường nối")
            hover.append("<br>".join(lines))
        small_text = n > 50
        fig.add_trace(Scatter(
            x=pos[members, 0], y=pos[members, 1],
            mode="markers+text" if labeled & set(members) else "markers",
            text=[g.name_of[u] if u in labeled else "" for u in members],
            textposition="top center" if small_text else "middle center",
            textfont=dict(color=INK if small_text else "#ffffff", size=9 if phone and not small_text else 11 if small_text else 12, family=FONT),
            marker=dict(size=[max(size[u], 12) if u in on_path else size[u] for u in members], color=color, opacity=1,
                        line=dict(color=[INK if u in on_path else SURFACE for u in members],
                                  width=[3 if u in on_path else (0.5 if big else 2) for u in members])),
            hovertext=hover, hoverinfo="text", name=name, legendgroup=name, showlegend=legend,
            hoverlabel=dict(bgcolor=SURFACE, bordercolor=color, font=dict(family=FONT, color=INK, size=13)),
        ))

    fig.update_layout(
        height=400 if phone else 540, margin=dict(l=0, r=0, t=4, b=0),
        paper_bgcolor=SURFACE, plot_bgcolor=SURFACE, font=dict(family=FONT, color=INK_2),
        xaxis=dict(visible=False), yaxis=dict(visible=False, scaleanchor="x", scaleratio=1),
        dragmode="pan", hovermode="closest", showlegend=comm is not None,
        legend=dict(orientation="h", yanchor="top", y=-0.02, x=0, bgcolor="rgba(0,0,0,0)", font=dict(size=12), itemsizing="constant"),
    )
    return fig


def _base(fig, height):
    """Kiểu chung cho biểu đồ số liệu: lưới mảnh, cột bo góc, ô thông tin nền trắng."""
    fig.update_layout(
        height=height, margin=dict(l=8, r=8, t=12, b=8), paper_bgcolor=SURFACE, plot_bgcolor=SURFACE,
        font=dict(family=FONT, color=INK_2, size=12), showlegend=False, bargap=0.4, barcornerradius=4,
        separators=",.", hoverlabel=dict(bgcolor=SURFACE, bordercolor=GRID, font=dict(family=FONT, color=INK, size=13)),
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False, automargin=True, fixedrange=True, title_font_size=12, ticklabelstandoff=6)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, automargin=True, fixedrange=True, title_font_size=12)
    return fig


def _rows(fig, count, longest, row=34):
    """Thanh ngang: bỏ lưới và trục số vì mỗi thanh đã ghi giá trị ở đầu."""
    _base(fig, row * count + 24)
    fig.update_xaxes(visible=False, range=[0, longest * 1.15 or 1])
    fig.update_yaxes(type="category", showgrid=False, ticksuffix="  ", tickfont=dict(color=INK, size=13))
    fig.update_traces(width=0.6, textposition="outside", cliponaxis=False, textfont=dict(color=INK, size=12))
    return fig


def _columns(fig, count, height, x_title, y_title):
    """Cột đứng có ghi số trên đầu; ít cột thì giữ cột hẹp cho cân đối."""
    _base(fig, height)
    fig.update_layout(bargap=max(0.35, 1 - 0.05 * count))
    fig.update_xaxes(title_text=x_title, showgrid=False, dtick=1)
    fig.update_yaxes(title_text=y_title, showticklabels=False, showgrid=False, rangemode="tozero")
    fig.update_traces(textposition="outside", cliponaxis=False, textfont=dict(color=INK, size=12))
    return fig


def _step(top, bins=30):
    """Độ rộng cột đẹp (1, 2, 5, 10, 20…) để biểu đồ có không quá `bins` cột."""
    size = 1
    while top / size > bins:
        size = size * 5 // 2 if str(size)[0] == "2" else size * 2
    return size


def degree_figure(g, height=300):
    """Phân bố bậc: số người theo số bạn (mạng lớn thì gộp thành khoảng), kèm vạch trung bình."""
    degree = [g.degree(u) for u in range(g.num_vertices())]
    step = _step(max(degree))
    count = {}
    for d in degree:
        count[d // step] = count.get(d // step, 0) + 1
    bins = sorted(count)
    label = [f"{b * step} bạn" if step == 1 else f"{b * step}–{(b + 1) * step - 1} bạn" for b in bins]
    fig = go.Figure(go.Bar(x=[b * step + (step - 1) / 2 for b in bins], y=[count[b] for b in bins],
                           width=step * (0.5 if step == 1 else 0.88), marker_color=CATEGORICAL[0], customdata=label,
                           hovertemplate="<b>%{customdata}</b><br>%{y:,} người<extra></extra>"))
    _base(fig, height)
    fig.update_xaxes(title_text="Số bạn", showgrid=False)
    fig.update_yaxes(title_text="Số người", tickformat=",d")
    mean = sum(degree) / len(degree)
    fig.add_vline(x=mean, line=dict(color=INK_2, width=1.5, dash="6px,4px"))
    fig.add_annotation(x=mean, y=1, yref="paper", text=f"Trung bình {mean:.1f} bạn".replace(".", ","),
                       showarrow=False, xanchor="left", xshift=6, font=dict(color=INK, size=12), bgcolor=SURFACE)
    return fig


def reach_figure(counts, total, height=270):
    """Số người cách đúng 1, 2, 3… bước; rê chuột xem số cộng dồn."""
    steps = list(range(1, len(counts) + 1))
    done = [sum(counts[:i]) for i in steps]
    fig = go.Figure(go.Bar(
        x=steps, y=counts, marker_color=CATEGORICAL[0], text=[f"{c:,}".replace(",", ".") for c in counts],
        customdata=[(d, 100 * d / total) for d in done],
        hovertemplate="<b>Cách %{x} bước</b><br>%{y:,} người<br>Cộng dồn: %{customdata[0]:,} người "
                      "(%{customdata[1]:.0f}% mạng)<extra></extra>"))
    return _columns(fig, len(counts), height, "Số bước", "Số người")


def community_figure(comm, height=270):
    """Số người trong từng cộng đồng, cùng màu và số thứ tự với hình mạng."""
    groups, colors = groups_of(comm), community_colors(comm)
    fig = go.Figure(go.Bar(
        x=list(range(1, len(groups) + 1)), y=[len(m) for m in groups], marker_color=[colors[comm[m[0]]] for m in groups],
        text=[f"{len(m):,}".replace(",", ".") for m in groups],
        customdata=[100 * len(m) / len(comm) for m in groups],
        hovertemplate="<b>Cộng đồng %{x}</b><br>%{y:,} người (%{customdata:.1f}% mạng)<extra></extra>"))
    return _columns(fig, len(groups), height, "Cộng đồng", "Số người")


def ranking_figure(g, scores, order, comm, label):
    """Thanh ngang cho top k, màu theo cộng đồng của từng người."""
    colors, number = community_colors(comm), community_number(comm)
    order = list(reversed(order))               # nguoi dung dau nam tren cung
    fig = go.Figure(go.Bar(
        x=[scores[u] for u in order], y=[g.name_of[u] for u in order], orientation="h",
        marker_color=[colors[comm[u]] for u in order], text=[f"{scores[u]:.4f}".replace(".", ",") for u in order],
        customdata=[(number[comm[u]], g.degree(u)) for u in order],
        hovertemplate="<b>Người %{y}</b><br>" + label + ": %{x:.4f}<br>Số bạn: %{customdata[1]}"
                      "<br>Cộng đồng %{customdata[0]}<extra></extra>",
    ))
    return _rows(fig, len(order), max(scores[u] for u in order), row=40)   # cao bang bang xep hang ben canh


def person_figure(g, pos, comm, u, phone=False):
    """Mạng nền xám, làm nổi một người và bạn bè của người đó; màu bạn là cộng đồng của họ."""
    n = g.num_vertices()
    big = n > 500
    Scatter = go.Scattergl if big else go.Scatter
    fig = go.Figure()
    friends = g.adj[u]
    edges = [(a, b) for a in range(n) for b in g.adj[a] if a < b and u not in (a, b)]
    for pairs, color, width, opacity in [(edges, EDGE, 0.4 if big else 0.8, 0.35),
                                         ([(u, v) for v in friends], INK_2, 0.6 if len(friends) > 60 else 1.5, 0.7)]:
        xs, ys = _edges(pos, pairs)
        fig.add_trace(Scatter(x=xs, y=ys, mode="lines", line=dict(color=color, width=width), opacity=opacity,
                              hoverinfo="skip", showlegend=False))

    colors, number = community_colors(comm), community_number(comm)
    by = {}
    for v in friends:
        by.setdefault(number[comm[v]], []).append(v)
    size = (5 if big else 9 if n > 300 else 14 if n > 60 else 24) * (0.65 if phone else 1)
    others = [v for v in range(n) if v != u and v not in friends]
    layers = [(f"Chưa quen ({len(others)} người)", "#d5d9e4", others, size)]
    layers += [(f"Bạn ở cộng đồng {i} ({len(m)} người)", colors[comm[m[0]]], m, size * (1.4 if n > 60 else 1))
               for i, m in sorted(by.items())]
    layers.append((f"Người {g.name_of[u]}", colors[comm[u]], [u], max(size * 1.5, 16)))
    text = n <= 50
    for name, color, members, s in layers:
        if not members:
            continue
        me = members == [u]
        fig.add_trace(Scatter(
            x=pos[members, 0], y=pos[members, 1], mode="markers+text" if text or me else "markers",
            text=[g.name_of[v] for v in members], textposition="middle center" if text else "top center",
            textfont=dict(color="#ffffff" if text and color != "#d5d9e4" else INK, size=9 if phone and text else 12, family=FONT),
            marker=dict(size=s, color=color, opacity=1, line=dict(color=INK if me else SURFACE, width=3 if me else 0.5 if big else 2)),
            customdata=[g.degree(v) for v in members],
            hovertemplate="<b>%{text}</b><br>Số bạn: %{customdata}<extra></extra>", name=name,
        ))
    fig.update_layout(
        height=400 if phone else 480, margin=dict(l=0, r=0, t=4, b=0), paper_bgcolor=SURFACE, plot_bgcolor=SURFACE,
        font=dict(family=FONT, color=INK_2), xaxis=dict(visible=False),
        yaxis=dict(visible=False, scaleanchor="x", scaleratio=1), dragmode="pan", hovermode="closest",
        legend=dict(orientation="h", yanchor="top", y=-0.02, x=0, font=dict(size=12), itemsizing="constant"),
    )
    return fig


def spread_figure(g, pos, rounds, phone=False):
    """Mạng tô màu theo đợt biết tin: đậm là biết sớm, xám là chưa biết."""
    n = g.num_vertices()
    big = n > 500
    Scatter = go.Scattergl if big else go.Scatter
    xs, ys = _edges(pos, [(u, v) for u in range(n) for v in g.adj[u] if u < v])
    fig = go.Figure(Scatter(x=xs, y=ys, mode="lines", line=dict(color=EDGE, width=0.4 if big else 1),
                            opacity=0.5 if big else 0.85, hoverinfo="skip", showlegend=False))
    informed = {u for r in rounds for u in r}
    late = [u for r in rounds[4:] for u in r]
    buckets = [("Chưa biết tin", "#d5d9e4", [u for u in range(n) if u not in informed]),
               ("Người khởi đầu", CATEGORICAL[1], rounds[0])]
    buckets += [(f"Đợt {i}", c, r) for i, (c, r) in enumerate(zip(WAVES, rounds[1:4]), 1)]
    buckets.append(("Đợt 4 trở đi", LATE, late))
    text = n <= 50
    for name, color, members in buckets:
        if not members:
            continue
        fig.add_trace(Scatter(
            x=pos[members, 0], y=pos[members, 1], mode="markers+text" if text else "markers",
            text=[g.name_of[u] for u in members], textposition="middle center",
            textfont=dict(color=INK if color in ("#d5d9e4", LATE) else "#ffffff", size=9 if phone else 12, family=FONT),
            marker=dict(size=(5 if big else 24 if text else 11) * (0.65 if phone else 1), color=color, line=dict(color=SURFACE, width=0.5 if big else 2)),
            hovertemplate="<b>%{text}</b><br>" + name + "<extra></extra>", name=f"{name} ({len(members)} người)",
        ))
    fig.update_layout(
        height=400 if phone else 480, margin=dict(l=0, r=0, t=4, b=0), paper_bgcolor=SURFACE, plot_bgcolor=SURFACE,
        font=dict(family=FONT, color=INK_2), xaxis=dict(visible=False),
        yaxis=dict(visible=False, scaleanchor="x", scaleratio=1), dragmode="pan", hovermode="closest",
        legend=dict(orientation="h", yanchor="top", y=-0.02, x=0, font=dict(size=12), itemsizing="constant"),
    )
    return fig


def growth_figure(rounds, n, height=220):
    """Tổng số người biết tin sau mỗi đợt kể."""
    total = [sum(map(len, rounds[:i + 1])) for i in range(len(rounds))]
    last = len(total) - 1
    fig = go.Figure(go.Scatter(
        x=list(range(len(total))), y=total, mode="lines+markers+text", line=dict(color=CATEGORICAL[0], width=2),
        marker=dict(size=8, color=CATEGORICAL[0], line=dict(color=SURFACE, width=2)), fill="tozeroy", fillcolor="rgba(67,87,198,.10)",
        text=["" if i < last else f"{total[i]:,} người".replace(",", ".") for i in range(len(total))],
        textposition="top left", textfont=dict(color=INK, size=12), cliponaxis=False,
        customdata=[(len(r), 100 * t / n) for r, t in zip(rounds, total)],
        hovertemplate="<b>Đợt %{x}</b><br>Thêm %{customdata[0]:,} người<br>Tổng %{y:,} người "
                      "(%{customdata[1]:.0f}% mạng)<extra></extra>"))
    _base(fig, height)
    fig.update_xaxes(title_text="Đợt kể", showgrid=False, tickformat="d", dtick=1 if last <= 20 else None)
    fig.update_yaxes(title_text="Số người biết tin", tickformat=",d", range=[0, total[-1] * 1.2], nticks=5)
    return fig


def bar_figure(values, unit):
    """Thanh ngang so các cách chọn người khởi đầu, cao nhất nằm trên cùng."""
    names = sorted(values, key=lambda k: values[k])
    fig = go.Figure(go.Bar(
        x=[values[k] for k in names], y=names, orientation="h",
        marker_color=[MEASURE_COLORS.get(k, OTHER) for k in names],
        text=[f"{values[k]:,.1f}".translate(str.maketrans(",.", ".,")) for k in names],
        hovertemplate="<b>%{y}</b><br>%{x:,.1f} " + unit + "<extra></extra>",
    ))
    return _rows(fig, len(names), max(values.values()))


def removal_figure(curves, n, height=380):
    """Tỉ lệ người còn trong nhóm lớn nhất theo tỉ lệ người đã xoá; xoá ngẫu nhiên là đường xám nét đứt."""
    fig = go.Figure()
    for name, curve in curves.items():
        color = MEASURE_COLORS.get(name)
        fig.add_trace(go.Scatter(x=[100 * i / n for i in range(n + 1)], y=[100 * c / n for c in curve], mode="lines",
                                 name=name, line=dict(color=color or INK_2, width=2, dash=None if color else "6px,4px"),
                                 hovertemplate="%{y:.1f}%"))
    _base(fig, height)
    fig.update_xaxes(title_text="Tỉ lệ người đã xoá", showgrid=False, range=[0, 100],
                     tickvals=[0, 20, 40, 60, 80, 100], ticktext=["0%", "20%", "40%", "60%", "80%", "100%"], hoverformat=".1f",
                     showspikes=True, spikemode="across", spikethickness=1, spikecolor=OTHER, spikedash="solid")
    fig.update_yaxes(title_text="Nhóm lớn nhất còn lại", ticksuffix="%", range=[0, 104], tickvals=[0, 25, 50, 75, 100])
    fig.update_layout(showlegend=True, hovermode="x unified", margin_r=24, legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    return fig


def lines_figure(xs, series, x_title, y_title, unit="", percent=False, reverse=False, height=300):
    """Đường so sánh các cách làm khi một điều kiện thay đổi; các mốc x cách đều nhau.

    percent: giá trị 0..1 hiện thành %; reverse: trục đảo ngược (hạng 1 nằm trên cùng).
    """
    fig = go.Figure()
    for name, ys in series.items():
        color = METHOD_COLORS.get(name)          # duong khong co mau rieng la dap an that: xam, net dut
        fig.add_trace(go.Scatter(
            x=xs, y=[100 * y for y in ys] if percent else ys, name=name, mode="lines+markers",
            line=dict(color=color or INK_2, width=2, dash=None if color else "6px,4px"),
            marker=dict(size=8, color=color or INK_2, line=dict(color=SURFACE, width=2)),
            hovertemplate="%{y:.0f}" + ("%" if percent else unit)))
    _base(fig, height)
    fig.update_xaxes(type="category", title_text=x_title, showgrid=False)
    fig.update_yaxes(title_text=y_title, ticksuffix="%" if percent else "")
    if percent:
        fig.update_yaxes(range=[0, 106], tickvals=[0, 25, 50, 75, 100])
    elif reverse:
        top = max(max(ys) for ys in series.values())
        fig.update_yaxes(range=[top * 1.08, -top * 0.05], tickvals=[1, *range(50, int(top) + 1, 50)])
    fig.update_layout(showlegend=True, hovermode="x unified", margin_r=20,
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    return fig


def hits_figure(everyone, few, labels=("Mọi người", "Người ít bạn"), longest=100, digits=0):
    """Tỉ lệ của từng cách ở hai trường hợp, mặc định là gợi ý trúng với mọi người và người ít bạn; cách tốt nhất nằm trên cùng."""
    names = sorted(everyone, key=lambda k: everyone[k])
    fig = go.Figure()
    for label, values, color in ((labels[1], few, "#98a4ea"), (labels[0], everyone, "#26357f")):
        fig.add_trace(go.Bar(x=[100 * values[k] for k in names], y=names, orientation="h", name=label, marker_color=color,
                             text=[f"{100 * values[k]:.{digits}f}%".replace(".", ",") for k in names],
                             hovertemplate="<b>%{y}</b><br>" + label + ": %{x:.1f}%<extra></extra>"))
    _rows(fig, len(names), longest, row=58)
    fig.update_traces(width=0.36)
    fig.update_layout(barmode="group", bargap=0.25, showlegend=True, height=58 * len(names) + 60,
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, traceorder="reversed"))
    return fig
