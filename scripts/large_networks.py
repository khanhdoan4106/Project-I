"""Thử trên mạng lớn: sai số khi lấy mẫu, thời gian, bộ nhớ và các hạn chế so với hệ thống thực tế.

Dùng Facebook (có sẵn), ego-Twitter và com-DBLP của SNAP. Kết quả ghi vào docs/mang-lon.md.

Cách chạy (từ thư mục gốc của repo, mất 10–15 phút):
    python scripts/download_large.py
    python scripts/large_networks.py
"""

import json
import platform
import random
import sys
import time
import tracemalloc
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from sna.centrality import approx_betweenness, approx_closeness, degree_centrality  # noqa: E402
from sna.compare import overlap, rank_of, ranking, spearman  # noqa: E402
from sna.io import load_graph, read_edges  # noqa: E402
from sna.linkpred import hide_edges  # noqa: E402
from sna.louvain import louvain, modularity  # noqa: E402
from sna.pagerank import pagerank  # noqa: E402
from sna.traversal import connected_components  # noqa: E402

RAW = ROOT / "data" / "raw"
FACEBOOK = ROOT / "data" / "facebook_combined.txt"
TWITTER = RAW / "twitter_combined.txt"
DBLP = RAW / "com-dblp.ungraph.txt"
OUT = ROOT / "docs" / "mang-lon.md"
WORKERS = 4                                  # moi tien trinh giu mot ban do thi nen khong mo nhieu hon
SAMPLES = [50, 100, 200, 500]                # so dinh mau thu tren Facebook
SEEDS = 5
K = 200                                      # so dinh mau tren mang lon
TIMED = 10                                   # so dinh mau khi do thoi gian
FRIENDS = [(0, 5), (6, 20), (21, 100), (101, 10**9)]


def num(x, digits=0):
    return f"{x:,.{digits}f}".translate(str.maketrans(",.", ".,"))


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|---" + "|---:" * (len(head) - 1) + "|"] + [
        "| " + " | ".join(row) + " |" for row in rows] + [""]


def timed(f, *args):
    t0 = time.perf_counter()
    out = f(*args)
    return out, time.perf_counter() - t0


# ---------------------------------------------------------------- 1. sai so khi lay mau
def sampling_trial(seed):
    # diem uoc luong voi tung so dinh mau, cung mot thu tu ngau nhien
    g = load_graph(FACEBOOK)
    order = random.Random(seed).sample(range(g.num_vertices()), max(SAMPLES))
    out = {}
    for k in SAMPLES:
        out[k] = approx_closeness(g, order[:k]), approx_betweenness(g, order[:k])
    return out


def sampling_section(trials):
    exact = json.loads((RAW / "do-do-facebook.json").read_text(encoding="utf-8"))
    rows = []
    for k in SAMPLES:
        row = [num(k)]
        for i, name in enumerate(["Closeness", "Betweenness"]):
            runs = [t[k][i] for t in trials]
            row += [num(sum(spearman(r, exact[name]) for r in runs) / SEEDS, 3),
                    num(100 * sum(overlap(r, exact[name], 50) for r in runs) / SEEDS) + "%"]
        rows.append(row)
    return ["## 1. Sai số khi lấy mẫu", "",
            f"Mạng Facebook, so với kết quả chính xác, trung bình {SEEDS} lần lấy mẫu. ρ là tương quan hạng Spearman, "
            "top 50 là tỉ lệ trùng 50 người đứng đầu.", ""] + table(
        ["Số đỉnh mẫu", "Closeness ρ", "top 50", "Betweenness ρ", "top 50"], rows)


# ---------------------------------------------------------------- 2. mang lon
def basics(path):
    tracemalloc.start()
    g = load_graph(path)
    memory = tracemalloc.get_traced_memory()[0] / 2**20
    tracemalloc.stop()
    _, t_load = timed(load_graph, path)
    (_, parts), t_cc = timed(connected_components, g)
    pr, t_pr = timed(pagerank, g)
    comm, t_lv = timed(louvain, g)
    few = random.Random(0).sample(range(g.num_vertices()), TIMED)
    per_source = [timed(f, g, few)[1] / TIMED for f in (approx_closeness, approx_betweenness)]
    return {"g": g, "memory": memory, "parts": parts, "pr": pr, "comm": comm, "q": modularity(g, comm),
            "times": [t_load, t_cc, t_pr, t_lv], "per_source": per_source}


def sampled(kind, path, seed):
    g = load_graph(path)
    sources = random.Random(seed).sample(range(g.num_vertices()), K)
    return (approx_closeness if kind == "Closeness" else approx_betweenness)(g, sources)


def large_section(nets, jobs):
    rows, times, stable = [], [], []
    for name, net in nets.items():
        g, n = net["g"], net["g"].num_vertices()
        sizes = Counter(net["comm"]).most_common()
        rows.append([name, num(n), num(g.num_edges()), num(2 * g.num_edges() / n, 1), num(net["memory"]) + " MB",
                     num(net["parts"]), num(len(sizes)), num(sizes[0][1]), num(net["q"], 3)])
        clo, bet = [[jobs[kind, name, seed].result() for seed in (0, 1)] for kind in ("Closeness", "Betweenness")]
        net["measures"] = {"Degree": degree_centrality(g), "Closeness": clo[0], "Betweenness": bet[0],
                           "PageRank": net["pr"]}
        t = net["per_source"]
        times.append([name] + [num(x, 1) for x in net["times"]] + [num(x * K) for x in t]
                     + [num(x * n / 3600) + " giờ" for x in t])
        stable.append([name] + [x for a, b in (clo, bet) for x in
                                (num(spearman(a, b), 3), num(100 * overlap(a, b, 50)) + "%")])
    return (["## 2. Chạy trên mạng lớn", ""]
            + table(["Mạng", "Số người", "Số quan hệ", "Bậc TB", "Bộ nhớ đồ thị", "Số TPLT", "Số cộng đồng",
                     "Cộng đồng lớn nhất", "Modularity"], rows)
            + [f"Thời gian (giây), chạy lần lượt từng thuật toán. Cột Closeness và Betweenness ứng với {K} đỉnh mẫu, hai cột "
               f"cuối là khi chạy từ mọi đỉnh; cả bốn cột được suy ra từ thời gian chạy {TIMED} đỉnh.", ""]
            + table(["Mạng", "Đọc tệp", "TPLT", "PageRank", "Louvain", "Closeness", "Betweenness",
                     "Closeness đầy đủ", "Betweenness đầy đủ"], times)
            + [f"Không có kết quả chính xác để so, nên so hai lần lấy mẫu độc lập ({K} đỉnh mỗi lần): "
               "càng giống nhau thì ước lượng càng ổn định.", ""]
            + table(["Mạng", "Closeness ρ", "top 50", "Betweenness ρ", "top 50"], stable))


def leaders_section(nets):
    rows = []
    for name, net in nets.items():
        m, g = net["measures"], net["g"]
        star = ranking(m["Degree"])[0]
        others = [x for x in m if x != "Degree"]
        rows.append([name, num(g.degree(star))] + [num(rank_of(m[x], star)) for x in others]
                    + [num(100 * overlap(m["Degree"], m[x], 50)) + "%" for x in others])
    return ["## 3. Người nhiều bạn nhất", "",
            "Hạng của người nhiều bạn nhất ở ba độ đo kia, và tỉ lệ trùng top 50 của Degree với từng độ đo.", ""] + table(
        ["Mạng", "Số bạn", "Hạng Clo.", "Hạng Bet.", "Hạng PR", "Trùng Clo.", "Trùng Bet.", "Trùng PR"], rows)


# ---------------------------------------------------------------- 4. han che
def labels_section(net):
    """DBLP: cộng đồng thật là nơi đăng bài, một người có thể thuộc nhiều cộng đồng."""
    g, comm = net["g"], net["comm"]
    with open(RAW / "com-dblp.all.cmty.txt", encoding="utf-8") as f:
        real = [[g.id_of[x] for x in line.split()] for line in f]
    joined = Counter(u for members in real for u in members)
    shuffled = comm[:]
    random.Random(0).shuffle(shuffled)

    def best_f1(labels):
        # moi cong dong that lay nhom khop nhat; F1 = 2 * so nguoi chung / tong kich thuoc hai nhom
        sizes = Counter(labels)
        return sum(max(2 * both / (len(members) + sizes[c]) for c, both in Counter(labels[u] for u in members).items())
                   for members in real) / len(real)

    real_sizes = sorted(map(len, real))
    many = sum(x > 1 for x in joined.values())
    return ["### Mỗi người chỉ thuộc một cộng đồng", "",
            f"- com-DBLP có {num(len(real))} cộng đồng thật, cỡ trung vị {real_sizes[len(real) // 2]} người. "
            f"Trong {num(len(joined))} người có nhãn, {num(many)} người ({num(100 * many / len(joined), 1)}%) "
            "thuộc từ hai cộng đồng trở lên.",
            f"- Louvain chỉ tìm ra {num(len(set(comm)))} nhóm. F1 trung bình với nhóm khớp nhất là {num(best_f1(comm), 3)}; "
            f"xáo trộn nhãn ngẫu nhiên thì được {num(best_f1(shuffled), 3)}.", ""]


def directed_pagerank(follows, n, alpha=0.85, tol=1e-6):
    # nhu sna.pagerank nhung diem chi truyen tu nguoi theo doi sang nguoi duoc theo doi
    x = [1 / n] * n
    while True:
        new = [0.0] * n
        lost = 0.0
        for u in range(n):
            if not follows[u]:
                lost += x[u]
                continue
            share = alpha * x[u] / len(follows[u])
            for v in follows[u]:
                new[v] += share
        base = (1 - alpha + alpha * lost) / n
        new = [p + base for p in new]
        err = sum(abs(a - b) for a, b in zip(new, x))
        x = new
        if err < n * tol:
            return x


def direction_section(net):
    g, n = net["g"], net["g"].num_vertices()
    follows = [set() for _ in range(n)]
    for a, b in read_edges(TWITTER):
        if a != b:
            follows[g.id_of[a]].add(g.id_of[b])
    one_way = sum(u not in follows[v] for u in range(n) for v in follows[u])
    pr = directed_pagerank(follows, n)
    return ["### Bỏ qua hướng theo dõi", "",
            f"- Trên ego-Twitter, {num(100 * one_way / g.num_edges(), 1)}% số quan hệ chỉ có một chiều.",
            f"- PageRank vô hướng so với có hướng: ρ = {num(spearman(net['pr'], pr), 3)}, "
            f"trùng top 50 là {num(100 * overlap(net['pr'], pr, 50))}%.", ""]


def reach_trial(path):
    # giau 10% canh; voi tung nhom so ban con lai, bao nhieu ban bi giau con co ban chung voi nguoi do
    g = load_graph(path)
    rest, hidden = hide_edges(g, 0.1, random.Random(0))
    found, total = Counter(), Counter()
    for u, v in hidden:
        shared = not rest.adj[u].isdisjoint(rest.adj[v])
        for x in (u, v):
            i = next(i for i, (_, high) in enumerate(FRIENDS) if rest.degree(x) <= high)
            total[i] += 1
            found[i] += shared
    return [(found[i], total[i]) for i in range(len(FRIENDS))]


def reach_section(jobs):
    names = ["0–5 bạn", "6–20 bạn", "21–100 bạn", "trên 100 bạn"]
    rows = [[name] + [f"{num(100 * a / b, 1)}% ({num(b)})" if b else "–" for a, b in job.result()]
            for name, job in jobs.items()]
    return ["### Chỉ gợi ý được người có bạn chung", "",
            "Giấu 10% số quan hệ. Bảng ghi tỉ lệ bạn bị giấu còn ít nhất một bạn chung, tức là tỉ lệ tối đa mà số bạn "
            "chung, Jaccard và Adamic–Adar có thể tìm lại, chia theo số bạn còn lại của người được gợi ý "
            "(trong ngoặc là số trường hợp).", ""] + table(["Mạng", *names], rows)


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # pyright: ignore[reportAttributeAccessIssue]
    paths = {"Facebook": FACEBOOK, "ego-Twitter": TWITTER, "com-DBLP": DBLP}
    large = {"ego-Twitter": TWITTER, "com-DBLP": DBLP}
    nets = {name: basics(path) for name, path in large.items()}      # do thoi gian khi may chua chay viec khac
    print("Xong phần đo thời gian, đang chạy phần lấy mẫu")
    with ProcessPoolExecutor(WORKERS) as pool:
        jobs = {(kind, name, seed): pool.submit(sampled, kind, path, seed)
                for kind in ("Betweenness", "Closeness") for name, path in large.items() for seed in (0, 1)}
        reach = {name: pool.submit(reach_trial, path) for name, path in paths.items()}
        trials = [pool.submit(sampling_trial, seed) for seed in range(SEEDS)]
        lines = ["# Thử trên mạng lớn", "",
                 "Thời gian đo một lần nên chỉ để so xu hướng. TPLT là thành phần liên thông. "
                 f"Máy đo: Python {platform.python_version()}, {platform.system()} {platform.release()}. "
                 "Tạo lại bằng `python scripts/download_large.py` rồi `python scripts/large_networks.py`.", "",
                 "ego-Twitter được coi là vô hướng (có theo dõi ít nhất một chiều thì là quen nhau). "
                 "com-DBLP là mạng đồng tác giả, không phải mạng xã hội, dùng vì có nhãn cộng đồng.", ""]
        lines += sampling_section([t.result() for t in trials]) + large_section(nets, jobs) + leaders_section(nets)
        lines += ["## 4. Hạn chế đo được", ""] + labels_section(nets["com-DBLP"]) + direction_section(nets["ego-Twitter"])
        lines += reach_section(reach)
    OUT.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8", newline="\n")
    print("Đã ghi", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
