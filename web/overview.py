"""Lời giải thích và hình minh hoạ cho từng con số ở mục Tổng quan mạng."""

from base64 import b64encode
from html import escape

# mang mau 6 nguoi, 7 quan he dung chung cho cac hinh minh hoa
SPOTS = [(70, 62), (28, 28), (24, 92), (104, 104), (122, 40), (168, 66)]
LINKS = [(0, 1), (0, 2), (0, 3), (0, 4), (1, 2), (3, 4), (4, 5)]
HOT, DIM, WIRE = "#ff9a6b", "#5b6896", "#5b6896"


def _line(a, b, hot=False):
    return (f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{HOT if hot else WIRE}" '
            f'stroke-width="{3 if hot else 1.5}" stroke-linecap="round"/>')


def _node(p, hot=False, text="", r=11):
    label = (f'<text x="{p[0]}" y="{p[1] + 4}" text-anchor="middle" font-size="12" font-weight="700" '
             f'fill="{"#1b2236" if hot else "#ffffff"}">{text}</text>') if text != "" else ""
    return f'<circle cx="{p[0]}" cy="{p[1]}" r="{r}" fill="{HOT if hot else DIM}"/>{label}'


def _svg(body, title, w=196, h=128):
    # st.html loc bo the <svg> nen nhung hinh vao the <img>
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="sans-serif">{body}</svg>'
    return f'<img src="data:image/svg+xml;base64,{b64encode(svg.encode()).decode()}" alt="Minh hoạ: {title}">'


def picture(name):
    """Hình minh hoạ SVG; phần được tô cam là thứ con số đang đếm."""
    degree = [sum(u in e for e in LINKS) for u in range(len(SPOTS))]
    lines = "".join(_line(SPOTS[a], SPOTS[b]) for a, b in LINKS)
    if name == "Số người":
        body = lines + "".join(_node(p, True, i + 1) for i, p in enumerate(SPOTS))
        return _svg(body, name), "6 nút tô cam là 6 người."
    if name == "Số quan hệ":
        body = "".join(_line(SPOTS[a], SPOTS[b], True) for a, b in LINKS) + "".join(_node(p) for p in SPOTS)
        return _svg(body, name), "7 đoạn nối tô cam là 7 quan hệ."
    if name == "Bạn TB":
        body = lines + "".join(_node(p, True, d) for p, d in zip(SPOTS, degree))
        return _svg(body, name), f"Số trong nút là số bạn. Cộng lại được {sum(degree)}, chia 6 người ≈ 2,3."
    if name == "Bạn tối đa":
        body = "".join(_line(SPOTS[a], SPOTS[b], a == 0) for a, b in LINKS)
        body += "".join(_node(p, i == 0, d) for i, (p, d) in enumerate(zip(SPOTS, degree)))
        return _svg(body, name), "Người tô cam có 4 bạn, nhiều nhất trong hình."
    if name == "Thành phần":
        left, right = [(34, 34), (74, 58), (30, 92)], [(140, 38), (166, 90)]
        body = "".join(f'<ellipse cx="{x}" cy="64" rx="{rx}" ry="56" fill="none" stroke="{HOT}" stroke-width="1.5" '
                       f'stroke-dasharray="5 4"/>' for x, rx in ((48, 46), (152, 38)))
        body += _line(left[0], left[1]) + _line(left[1], left[2]) + _line(right[0], right[1])
        body += "".join(_node(p) for p in left + right)
        return _svg(body, name), "Hai nhóm không có đoạn nối nào giữa nhau: 2 thành phần."
    # mat do: cung 4 nguoi, ben trai it quan he, ben phai du moi cap
    square = [(18, 28), (78, 28), (78, 88), (18, 88)]
    pairs = [(a, b) for a in range(4) for b in range(a + 1, 4)]
    body = ""
    for dx, chosen, text in ((0, [(0, 1), (1, 2)], "2/6 ≈ 0,33"), (100, pairs, "6/6 = 1")):
        spots = [(x + dx, y) for x, y in square]
        body += "".join(_line(spots[a], spots[b], True) for a, b in chosen) + "".join(_node(p, r=9) for p in spots)
        body += f'<text x="{48 + dx}" y="120" text-anchor="middle" font-size="12" fill="#e9ecf5">{text}</text>'
    return _svg(body, name), "4 người có 6 cặp: bên trái 2 cặp quen nhau, bên phải cả 6."


def explain(name, info, star, vn):
    """(ý nghĩa, công thức LaTeX, giải thích ký hiệu, phép tính LaTeX trên mạng đang xem, lời đọc kết quả).

    star: tên người nhiều bạn nhất, vn: hàm viết số kiểu Việt Nam.
    """
    n, m, k = info["n"], info["m"], info["components"]

    def tex(x, digits=0):
        return vn(x, digits).replace(",", "{,}")      # dau phay thap phan, khong bi KaTeX chen khoang trang

    symbols = "<i>n</i>: số người, <i>m</i>: số quan hệ"
    return {
        "Số người": ("Số nút của mạng. Mỗi nút là một người.", r"n = |V|", "<i>V</i>: tập các nút",
                     f"n = {tex(n)}", f"Có {vn(n)} người khác nhau trong dữ liệu."),
        "Số quan hệ": ("Số cạnh của mạng. Mỗi cạnh nối hai người quen nhau; quan hệ là hai chiều nên chỉ đếm một lần.",
                       r"m = |E|", "<i>E</i>: tập các cạnh", f"m = {tex(m)}",
                       f"Có {vn(m)} cặp quen nhau, đã bỏ dòng trùng và người tự nối với mình."),
        "Bạn TB": ("Trung bình mỗi người quen bao nhiêu người. Nhân 2 vì mỗi quan hệ thêm một người bạn cho cả hai phía.",
                   r"\bar{d} = \frac{1}{n}\sum_{u \in V} d(u) = \frac{2m}{n}", f"<i>d(u)</i>: số bạn của người <i>u</i>, {symbols}",
                   rf"\bar{{d}} = \frac{{2 \times {tex(m)}}}{{{tex(n)}}} \approx {tex(info['avg_degree'], 1)}",
                   f"Mỗi người có trung bình {vn(info['avg_degree'], 1)} bạn."),
        "Bạn tối đa": ("Số bạn của người quen rộng nhất. Lớn hơn nhiều so với trung bình nghĩa là mạng có vài người làm trung tâm.",
                       r"d_{\max} = \max_{u \in V} d(u)", "<i>d(u)</i>: số bạn của người <i>u</i>",
                       rf"d_{{\max}} = {tex(info['max_degree'])}",
                       f"Đó là người {escape(star)}" + (f", nhiều bạn gấp {vn(info['max_degree'] / info['avg_degree'], 1)} lần trung bình."
                                                        if m else ".")),
        "Thành phần": ("Số nhóm tách rời: trong một nhóm, ai cũng tới được nhau qua các quan hệ; giữa hai nhóm thì không có đường nào.",
                       r"V = C_1 \cup C_2 \cup \dots \cup C_k", "mỗi <i>C</i> là một nhóm tìm được sau một lần duyệt BFS, <i>k</i> là số nhóm",
                       f"k = {tex(k)}", "Cả mạng nối liền thành một nhóm." if k == 1 else
                       f"Nhóm lớn nhất gồm {vn(info['largest_component'])} người."),
        "Mật độ": ("Tỉ lệ cặp quen nhau trên mọi cặp có thể có: 0 là không ai quen ai, 1 là tất cả đều quen nhau.",
                   r"D = \frac{m}{\binom{n}{2}} = \frac{2m}{n(n-1)}", symbols,
                   rf"D = \frac{{2 \times {tex(m)}}}{{{tex(n)} \times {tex(n - 1)}}} \approx {tex(info['density'], 3)}" if n > 1 else "D = 0",
                   f"Cứ 100 cặp thì khoảng {vn(100 * info['density'], 1)} cặp quen nhau." if n > 1 else
                   "Chỉ có một người nên chưa có cặp nào."),
    }[name]


def intro_html(name, title, meaning):
    """Phần đầu hộp giải thích: tên, ý nghĩa và hình minh hoạ."""
    image, caption = picture(name)
    return (f'<div class="ex"><div class="ex-title">{title}</div><p>{meaning}</p>'
            f'<figure>{image}<figcaption>{caption}</figcaption></figure></div>')


def reading(info, vn):
    """Một đoạn ngắn đọc các con số thành lời."""
    n, k = info["n"], info["components"]
    together = ("mọi người đều nối được tới nhau" if k == 1 else
                f"mạng tách thành {vn(k)} nhóm rời, nhóm lớn nhất chiếm {vn(100 * info['largest_component'] / n)}% số người")
    return (f"Trung bình mỗi người có <b>{vn(info['avg_degree'], 1)}</b> bạn; {together}. "
            f"Có <b>{vn(100 * info['density'], 1)}%</b> số cặp quen nhau.")
