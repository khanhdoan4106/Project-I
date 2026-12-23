"""Vẽ hình cho giao diện web: bố cục mạng, đồ thị tương tác, biểu đồ xếp hạng.

Chỉ phục vụ phần hiển thị; mọi thuật toán phân tích nằm trong src/sna.
Đỉnh được đánh chỉ số 0..n-1 giống Graph; tên hiển thị lấy từ g.name_of.
"""

import numpy as np
import plotly.graph_objects as go

# 8 màu dễ phân biệt (kể cả với người mù màu); cộng đồng thứ 9 trở đi gộp vào màu xám "Khác"
CATEGORICAL = ["#4357c6", "#e4683f", "#1a9c8c", "#873747", "#2e8fd6", "#c48a00", "#a34fb0", "#4f9a2f"]
OTHER = "#9aa1b5"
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
                   labels="auto", height=540):
    """Đồ thị mạng tương tác: rê chuột xem thông tin, cuộn để phóng to, bấm chú giải để ẩn/hiện cộng đồng."""
    n = g.num_vertices()
    big = n > 500
    Scatter = go.Scattergl if big else go.Scatter
    on_path = set(path or [])
    fig = go.Figure()

    pairs = [(u, v) for u in range(n) for v in g.adj[u] if u < v]
    xs, ys = _edges(pos, pairs)
    width = 0.4 if big else 0.7 if n > 80 else 1.1
    fig.add_trace(Scatter(x=xs, y=ys, mode="lines", line=dict(color=EDGE, width=width),
                          opacity=0.5 if big else 0.85, hoverinfo="skip", showlegend=False))
    if path and len(path) > 1:
        xs, ys = _edges(pos, list(zip(path[:-1], path[1:])))
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=INK, width=3.5),
                                 hoverinfo="skip", showlegend=False))

    if scores:
        hi = max(scores) or 1.0
        lo_size, hi_size = (4, 22) if big else (12, 40)
        size = [lo_size + (hi_size - lo_size) * scores[u] / hi for u in range(n)]
    else:
        size = [4 if big else 9 if n > 300 else 14 if n > 60 else 24] * n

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

    for name, color, members in buckets:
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
            textfont=dict(color=INK if small_text else "#ffffff", size=11 if small_text else 12, family=FONT),
            marker=dict(size=[size[u] for u in members], color=color, opacity=1,
                        line=dict(color=[INK if u in on_path else SURFACE for u in members],
                                  width=[3 if u in on_path else (0.5 if big else 1.2) for u in members])),
            hovertext=hover, hoverinfo="text", name=name,
            hoverlabel=dict(bgcolor=SURFACE, bordercolor=color, font=dict(family=FONT, color=INK, size=13)),
        ))

    fig.update_layout(
        height=height, margin=dict(l=0, r=0, t=4, b=0),
        paper_bgcolor=SURFACE, plot_bgcolor=SURFACE, font=dict(family=FONT, color=INK_2),
        xaxis=dict(visible=False), yaxis=dict(visible=False, scaleanchor="x", scaleratio=1),
        dragmode="pan", hovermode="closest", showlegend=comm is not None,
        legend=dict(orientation="h", yanchor="top", y=-0.02, x=0, bgcolor="rgba(0,0,0,0)", font=dict(size=12)),
    )
    return fig


def _base(fig, height):
    fig.update_layout(
        height=height, margin=dict(l=8, r=8, t=8, b=8), paper_bgcolor=SURFACE, plot_bgcolor=SURFACE,
        font=dict(family=FONT, color=INK_2, size=12), showlegend=False, bargap=0.25,
        separators=",.",
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False, automargin=True)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, automargin=True)
    return fig


def degree_figure(g, height=260):
    """Phân bố bậc: số người theo số bạn."""
    count = {}
    for u in range(g.num_vertices()):
        count[g.degree(u)] = count.get(g.degree(u), 0) + 1
    xs = sorted(count)
    fig = go.Figure(go.Bar(x=xs, y=[count[d] for d in xs], marker_color=CATEGORICAL[0],
                           hovertemplate="%{x} bạn: %{y} người<extra></extra>"))
    fig.update_xaxes(title_text="Số bạn")
    fig.update_yaxes(title_text="Số người")
    return _base(fig, height)


def ranking_figure(g, scores, order, comm, label, height=None):
    """Thanh ngang cho top k, màu theo cộng đồng của từng người."""
    colors, number = community_colors(comm), community_number(comm)
    order = list(reversed(order))               # nguoi dung dau nam tren cung
    fig = go.Figure(go.Bar(
        x=[scores[u] for u in order], y=[g.name_of[u] for u in order], orientation="h",
        marker_color=[colors[comm[u]] for u in order],
        text=[f"{scores[u]:.4f}".replace(".", ",") for u in order], textposition="outside", cliponaxis=False,
        customdata=[number[comm[u]] for u in order],
        hovertemplate="<b>%{y}</b><br>" + label + ": %{x:.4f}<br>Cộng đồng %{customdata}<extra></extra>",
    ))
    fig.update_yaxes(type="category", gridcolor=SURFACE, automargin=True, ticksuffix="  ")
    fig.update_xaxes(range=[0, max(scores[u] for u in order) * 1.2 or 1], automargin=True)
    return _base(fig, height or 28 * len(order) + 50)


def spread_figure(g, pos, rounds, height=480):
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
    buckets += [(f"Đợt {i}", c, r) for i, (c, r) in enumerate(zip(["#26357f", "#4357c6", "#8391e0"], rounds[1:4]), 1)]
    buckets.append(("Đợt 4 trở đi", "#b4bdf0", late))
    text = n <= 50
    for name, color, members in buckets:
        if not members:
            continue
        fig.add_trace(Scatter(
            x=pos[members, 0], y=pos[members, 1], mode="markers+text" if text else "markers",
            text=[g.name_of[u] for u in members], textposition="middle center",
            textfont=dict(color=INK if color in ("#d5d9e4", "#b4bdf0", "#8391e0") else "#ffffff", size=12, family=FONT),
            marker=dict(size=5 if big else 24 if text else 11, color=color, line=dict(color=SURFACE, width=0.5 if big else 1.2)),
            hovertemplate="<b>%{text}</b><br>" + name + "<extra></extra>", name=f"{name} ({len(members)} người)",
        ))
    fig.update_layout(
        height=height, margin=dict(l=0, r=0, t=4, b=0), paper_bgcolor=SURFACE, plot_bgcolor=SURFACE,
        font=dict(family=FONT, color=INK_2), xaxis=dict(visible=False),
        yaxis=dict(visible=False, scaleanchor="x", scaleratio=1), dragmode="pan", hovermode="closest",
        legend=dict(orientation="h", yanchor="top", y=-0.02, x=0, font=dict(size=12)),
    )
    return fig


def bar_figure(values, label):
    """Thanh ngang cho vài giá trị có tên, cao nhất nằm trên cùng."""
    names = sorted(values, key=lambda k: values[k])
    fig = go.Figure(go.Bar(
        x=[values[k] for k in names], y=names, orientation="h", marker_color=CATEGORICAL[0],
        text=[f"{values[k]:.1f}".replace(".", ",") for k in names], textposition="outside", cliponaxis=False,
        hovertemplate="<b>%{y}</b>: %{x:.1f}<extra></extra>",
    ))
    fig.update_yaxes(gridcolor=SURFACE, ticksuffix="  ")
    fig.update_xaxes(title_text=label, range=[0, max(values.values()) * 1.15])
    return _base(fig, 34 * len(names) + 70)


def removal_figure(curves, n, height=340):
    """Tỉ lệ người còn trong nhóm lớn nhất theo tỉ lệ người đã xoá."""
    fig = go.Figure()
    for (name, curve), color in zip(curves.items(), CATEGORICAL):
        fig.add_trace(go.Scatter(x=[100 * i / n for i in range(n + 1)], y=[100 * c / n for c in curve], mode="lines",
                                 name=name, line=dict(color=color, width=2.2),
                                 hovertemplate="Xoá %{x:.1f}%: còn %{y:.1f}%<extra>" + name + "</extra>"))
    fig.update_xaxes(title_text="Tỉ lệ người đã xoá (%)")
    fig.update_yaxes(title_text="Nhóm lớn nhất (% số người)", rangemode="tozero")
    _base(fig, height)
    fig.update_layout(showlegend=True, legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    return fig
