"""So sánh các cách làm khác nhau để thấy điểm mạnh, điểm yếu và trường hợp phù hợp.

- Mạng thật: Karate Club, Facebook, ego-Twitter, com-DBLP.
- Thí nghiệm có kiểm soát: mạng tự tạo đã biết đáp án, tăng dần độ khó; thêm bạn ảo để thử đánh lừa độ đo.
Số liệu ghi vào data/so-sanh.json (trang So sánh trên web đọc tệp này), nhận xét lấy từ web/compare.py,
ghép lại thành docs/so-sanh-thuat-toan.md.

Cách chạy (từ thư mục gốc của repo, mất vài phút):
    python scripts/download_large.py
    python scripts/extensions.py                     # để có sẵn điểm các độ đo của Facebook
    python scripts/compare_methods.py
    python scripts/compare_methods.py --chi-viet     # chỉ viết lại tài liệu từ số liệu đã có
"""

import json
import random
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from sna.centrality import betweenness_centrality, closeness_centrality, degree_centrality  # noqa: E402
from sna.compare import as_groups, group_match, rank_of  # noqa: E402
from sna.graph import Graph  # noqa: E402
from sna.io import load_graph, read_edges  # noqa: E402
from sna.labelprop import label_propagation  # noqa: E402
from sna.linkpred import adamic_adar, common_neighbors, hide_edges, jaccard, suggest, suggest_walk  # noqa: E402
from sna.louvain import louvain, modularity  # noqa: E402
from sna.pagerank import pagerank  # noqa: E402
from web import compare, compare_apps  # noqa: E402

DATA = ROOT / "data"
RAW = DATA / "raw"
OUT = ROOT / "docs" / "so-sanh-thuat-toan.md"
JSON = DATA / "so-sanh.json"
NETS = {
    "Karate Club": DATA / "karate.txt",
    "Facebook": DATA / "facebook_combined.txt",
    "ego-Twitter": RAW / "twitter_combined.txt",
    "com-DBLP": RAW / "com-dblp.ungraph.txt",
}
LINK_NETS = ["Facebook", "ego-Twitter", "com-DBLP"]      # Karate qua nho de giau canh
SEEDS = 3                                    # lan truyen nhan phu thuoc ngau nhien nen lay trung binh
PEOPLE = 300                                 # so nguoi duoc goi y thu moi lan giau canh
LINK_SEEDS = (0, 1, 2)
TOP = 10
FEW = 5                                      # "it ban" la con toi da 5 ban


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|---" * len(head) + "|"] + ["| " + " | ".join(map(str, r)) + " |" for r in rows] + [""]


def real_groups(name, g):
    """Các nhóm thật (danh sách đỉnh), hoặc None nếu mạng không có nhãn."""
    if name == "Karate Club":
        groups = {}
        for line in (DATA / "karate_labels.txt").read_text(encoding="utf-8").splitlines():
            u, club = line.split(maxsplit=1)
            groups.setdefault(club, []).append(g.id_of[u])
        return list(groups.values())
    if name == "com-DBLP":
        with open(RAW / "com-dblp.all.cmty.txt", encoding="utf-8") as f:
            groups = [[g.id_of[x] for x in line.split()] for line in f]
        return list({frozenset(r): r for r in groups}.values())        # tep co vai chuc nhom trung nhau
    return None


def f1(real, comm):
    return group_match(real, as_groups(comm))["f1"]


def community_trial(name, method, seed):
    g = load_graph(NETS[name])
    t0 = time.perf_counter()
    comm = louvain(g) if method == "Louvain" else label_propagation(g, random.Random(seed))
    seconds = time.perf_counter() - t0
    real = real_groups(name, g)
    sizes = Counter(comm)
    # moc so sanh: giu nguyen co cac nhom nhung xao tron nguoi; nhom cang nho thi F1 ngau nhien cang cao
    mixed = random.Random(seed).sample(comm, len(comm))
    return {"n": g.num_vertices(), "m": g.num_edges(), "groups": len(sizes), "largest": max(sizes.values()),
            "q": modularity(g, comm), "f1": f1(real, comm) if real else None,
            "f1_random": f1(real, mixed) if real else None, "seconds": seconds}


def link_trial(name, few, seed):
    """Giấu 10% cạnh, gợi ý 10 người cho từng người thử, đếm số bạn bị giấu tìm lại được."""
    rnd = random.Random(seed)
    rest, hidden = hide_edges(load_graph(NETS[name]), 0.1, rnd)
    lost = {}
    for u, v in hidden:
        lost.setdefault(u, set()).add(v)
        lost.setdefault(v, set()).add(u)
    pool = [u for u in sorted(lost) if not few or rest.degree(u) <= FEW]
    chosen = rnd.sample(pool, min(PEOPLE, len(pool)))
    popular = sorted(range(rest.num_vertices()), key=lambda v: (-rest.degree(v), v))[:TOP * 200]

    def by_popularity(u):
        return [v for v in popular if v != u and v not in rest.adj[u]][:TOP]

    methods = {
        "Đi ngẫu nhiên": lambda u: [v for v, _ in suggest_walk(rest, u, TOP)],
        "Adamic–Adar": lambda u: [v for v, _ in suggest(rest, u, adamic_adar, TOP)],
        "Số bạn chung": lambda u: [v for v, _ in suggest(rest, u, common_neighbors, TOP)],
        "Jaccard": lambda u: [v for v, _ in suggest(rest, u, jaccard, TOP)],
        "Người nhiều bạn nhất": by_popularity,
    }
    right, ms = {}, {}
    for label, f in methods.items():
        t0 = time.perf_counter()
        right[label] = [not lost[u].isdisjoint(f(u)) for u in chosen]
        ms[label] = 1000 * (time.perf_counter() - t0) / len(chosen)
    # tim ly do di ngau nhien tot hon: bo buoc thu ba, va xet rieng nguoi khong con ban chung voi ban bi giau
    walk, aa = right["Đi ngẫu nhiên"], right["Adamic–Adar"]
    far = [not any(rest.adj[u] & rest.adj[v] for v in lost[u]) for u in chosen]
    return {"people": len(chosen), "hits": {label: sum(x) / len(chosen) for label, x in right.items()}, "ms": ms,
            "two_steps": sum(not lost[u].isdisjoint(v for v, _ in suggest_walk(rest, u, TOP, 2)) for u in chosen) / len(chosen),
            "only_walk": sum(a > b for a, b in zip(walk, aa)), "only_aa": sum(a < b for a, b in zip(walk, aa)),
            "far": sum(far), "far_right": sum(a and b for a, b in zip(walk, far))}


# ---------------------------------------------------------------- thi nghiem co kiem soat
BLUR = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7]   # ti le quan he noi ngau nhien
CLIQUES = [5, 10, 20, 40, 80, 160, 320]      # so nhom nho
FAKES = [0, 5, 10, 20, 50]                   # so ban ao
TRIALS = 10
ORDINARY = 60                                # so nguoi duoc them ban ao


def blurred(mix, rnd, groups=10, size=50, degree=16):
    """Mạng 10 nhóm, mỗi nhóm 50 người; mỗi quan hệ có xác suất mix là nối với người bất kỳ thay vì người cùng nhóm."""
    g = Graph()
    n = groups * size
    for v in range(n):
        g.add_vertex(str(v))
    for u in range(n):
        for _ in range(degree // 2):
            v = rnd.randrange(n) if rnd.random() < mix else u // size * size + rnd.randrange(size)
            g.add_edge(str(u), str(v))
    return g, [list(range(i * size, (i + 1) * size)) for i in range(groups)]


def ring(count, size=5):
    """Vòng gồm nhiều nhóm 5 người quen nhau hết, hai nhóm cạnh nhau chỉ có một quan hệ."""
    g = Graph()
    for v in range(count * size):
        g.add_vertex(str(v))
    for i in range(count):
        for a in range(size):
            for b in range(a):
                g.add_edge(str(i * size + a), str(i * size + b))
        g.add_edge(str(i * size), str((i + 1) % count * size + 1))
    return g, [list(range(i * size, (i + 1) * size)) for i in range(count)]


def controlled_trial(kind, x, seed):
    rnd = random.Random(seed)
    g, real = blurred(x, rnd) if kind == "blur" else ring(x)
    truth = [i for i, members in enumerate(real) for _ in members]
    out = {"truth_q": modularity(g, truth)}
    for method, comm in (("Louvain", louvain(g)), ("Lan truyền nhãn", label_propagation(g, rnd))):
        out[method] = {"f1": f1(real, comm), "groups": len(set(comm)), "q": modularity(g, comm)}
    return out


def average(runs):
    if isinstance(runs[0], dict):
        return {k: average([r[k] for r in runs]) for k in runs[0]}
    return sum(runs) / len(runs)


def merge(runs):
    """Gộp các lần giấu cạnh: số đếm thì cộng, tỉ lệ thì lấy trung bình."""
    out = average(runs)
    for k in ("people", "only_walk", "only_aa", "far", "far_right"):
        out[k] = sum(r[k] for r in runs)
    return out


def fake_trial(u):
    """Hạng của người u ở 4 độ đo khi có thêm bạn ảo (mạng 500 người đầu của Facebook)."""
    out = []
    for count in FAKES:
        g = Graph()
        for v in range(500):
            g.add_vertex(str(v))
        for a, b in read_edges(NETS["Facebook"]):
            if int(a) < 500 and int(b) < 500:
                g.add_edge(a, b)
        for i in range(count):
            g.add_edge(str(u), f"ao{i}")
        out.append([rank_of(f(g)[:500], u) for f in     # chi xep hang 500 nguoi that
                    (degree_centrality, closeness_centrality, betweenness_centrality, pagerank)])
    return out


def ordinary_people(count):
    # nguoi co so ban o khoang giua bang xep hang (hang 200 den 300)
    g = Graph()
    for v in range(500):
        g.add_vertex(str(v))
    for a, b in read_edges(NETS["Facebook"]):
        if int(a) < 500 and int(b) < 500:
            g.add_edge(a, b)
    order = sorted(range(500), key=lambda u: (-g.degree(u), u))
    return random.Random(0).sample(order[199:300], count)


def seed_groups():
    """10 người đứng đầu từng độ đo nằm trong mấy cộng đồng, và có bao nhiêu người là bạn của ít nhất một người trong đó."""
    g = load_graph(NETS["Facebook"])
    comm = louvain(g)
    scores = json.loads((RAW / "do-do-facebook.json").read_text(encoding="utf-8"))    # do scripts/extensions.py ghi
    out = {}
    for name, score in scores.items():
        top = sorted(range(len(score)), key=lambda u: (-score[u], u))[:10]
        out[name] = {"groups": len({comm[u] for u in top}), "friends": len(set().union(*(g.adj[u] for u in top)))}
    return out


def measure_all():
    with ProcessPoolExecutor(4) as pool:
        links = {(name, few): [pool.submit(link_trial, name, few, seed) for seed in LINK_SEEDS] for name in LINK_NETS for few in (False, True)}
        comms = {(name, method, seed): pool.submit(community_trial, name, method, seed)
                 for name in NETS for method in ("Louvain", "Lan truyền nhãn")
                 for seed in range(1 if method == "Louvain" else SEEDS)}
        control = {(kind, x): [pool.submit(controlled_trial, kind, x, seed) for seed in range(TRIALS)]
                   for kind, xs in (("blur", BLUR), ("ring", CLIQUES)) for x in xs}
        fakes = [f.result() for f in [pool.submit(fake_trial, u) for u in ordinary_people(ORDINARY)]]
        out = {"communities": [], "links": [{"net": name, "few": few, **merge([job.result() for job in jobs])} for (name, few), jobs in links.items()]}
        for name in NETS:
            for method in ("Louvain", "Lan truyền nhãn"):
                runs = [job.result() for (a, b, _), job in comms.items() if (a, b) == (name, method)]
                mean = {k: None if runs[0][k] is None else average([r[k] for r in runs]) for k in runs[0]}
                out["communities"].append({"net": name, "method": method, **mean})
        for kind in ("blur", "ring"):
            out[kind] = [{"x": x, **average([job.result() for job in jobs])} for (k, x), jobs in control.items() if k == kind]
    out["seeds"] = seed_groups()
    # hang trung vi
    out["fakes"] = [{"count": count, **{m: median(run[i][j] for run in fakes)
                                        for j, m in enumerate(("Degree", "Closeness", "Betweenness", "PageRank"))}}
                    for i, count in enumerate(FAKES)]
    return out


def write_doc(d):
    vn, pct = compare.vn, compare.pct
    both = (compare.LOUVAIN, compare.LABELS)

    def verdict(methods, lessons):
        return ["### Mạnh, yếu và hợp khi nào", "", *table(compare.METHOD_HEAD, methods),
                "### Rút ra", "", *("- " + x for x in lessons), ""]

    text = compare.community_notes(d)
    lines = ["# So sánh các thuật toán", "",
             "Tạo lại bằng `python scripts/compare_methods.py` (xem các bước ở đầu tệp đó). Số liệu gốc nằm ở `data/so-sanh.json`.", "",
             "## 1. Chọn thuật toán nào?", "", *table(compare.CHOICES_HEAD, compare.choices(d) + compare_apps.choices(compare_apps.load())),
             "## 2. Tìm cộng đồng", "",
             compare.F1_NOTE, "",
             "### Khi các nhóm lẫn vào nhau", "",
             f"Mạng tự tạo gồm 10 nhóm, mỗi nhóm 50 người, trung bình {TRIALS} lần. Cột đầu là tỉ lệ quan hệ nối ngẫu nhiên.", "",
             *table(["Nối ngẫu nhiên", *both], [[pct(r["x"]), *(vn(r[m]["f1"], 3) for m in both)] for r in d["blur"]]),
             text["blur"] + " " + text["rest"], "",
             "### Khi có rất nhiều nhóm nhỏ", "",
             "Mạng tự tạo gồm các nhóm 5 người quen nhau hết, nối thành vòng.", "",
             *table(["Số nhóm thật", *(f"{m}: số nhóm" for m in both), *(f"{m}: F1" for m in both)],
                    [[r["x"], *(vn(r[m]["groups"], 1) for m in both), *(vn(r[m]["f1"], 3) for m in both)] for r in d["ring"]]),
             text["ring"], "",
             "### Trên mạng thật", "",
             f"Lan truyền nhãn lấy trung bình {SEEDS} lần chạy. Đoán bừa là F1 khi giữ cỡ nhóm nhưng xáo trộn người. "
             "Thời gian đo khi chạy nhiều việc cùng lúc nên chỉ để tham khảo.", "",
             *table(["Mạng", "Thuật toán", "Số cộng đồng", "Lớn nhất", "Modularity", "F1", "Đoán bừa", "Giây"],
                    [[r["net"], r["method"], vn(r["groups"]), vn(r["largest"]), vn(r["q"], 3),
                      *("–" if r[x] is None else vn(r[x], 3) for x in ("f1", "f1_random")), vn(r["seconds"], 1)] for r in d["communities"]]),
             text["real"], "", *verdict(compare.COMMUNITY_METHODS, compare.COMMUNITY_LESSONS)]
    text = compare.influence_notes(d)
    lines += ["## 3. Đo ảnh hưởng", "", "### Thử đánh lừa bằng bạn ảo", "",
              f"Lấy {ORDINARY} người có số bạn ở khoảng giữa trong mạng Facebook 500 người, thêm bạn ảo cho từng người rồi xem hạng ở giữa (trung vị).", "",
              *table(["Số bạn ảo", *compare.MEASURES], [[r["count"], *(vn(r[m]) for m in compare.MEASURES)] for r in d["fakes"]]),
              text["fakes"], "", "### Mỗi việc hợp với một độ đo", "",
              *table(compare.INFLUENCE_HEAD, compare.INFLUENCE_RESULTS), compare.INFLUENCE_CAPTION, "", text["seeds"], "",
              *verdict(compare.INFLUENCE_METHODS, compare.INFLUENCE_LESSONS),
              "## 4. Gợi ý kết bạn", "",
              f"Giấu 10% số quan hệ rồi gợi ý {TOP} người cho mỗi người thử, làm {len(LINK_SEEDS)} lần rồi gộp lại. Trúng là có ít nhất một người bạn bị giấu nằm trong {TOP} gợi ý.", ""]
    for few, title in ((False, "Mọi người"), (True, f"Người còn tối đa {FEW} bạn")):
        part = [r for r in d["links"] if r["few"] == few]
        lines += [f"{title}:", "", *table(["Cách gợi ý", *(f"{r['net']} ({r['people']} người)" for r in part)],
                                          [[m, *(pct(r["hits"][m], 1) for r in part)] for m in part[0]["hits"]])]
        lines += table(["Đi ngẫu nhiên so với Adamic–Adar", *(r["net"] for r in part)],
                       [["Bỏ bước thứ ba, chỉ đi 2 bước", *(pct(r["two_steps"], 1) for r in part)],
                        ["Số người chỉ đi ngẫu nhiên trúng", *(r["only_walk"] for r in part)],
                        ["Số người chỉ Adamic–Adar trúng", *(r["only_aa"] for r in part)],
                        ["Không còn bạn chung với bạn bị giấu", *(r["far"] for r in part)],
                        ["Trong đó đi ngẫu nhiên trúng", *(r["far_right"] for r in part)],
                        ["Mili giây cho mỗi người", *(f"{vn(r['ms'][compare.WALK], 1)} so với {vn(r['ms'][compare.AA], 1)}" for r in part)]])
    lines += [*verdict(compare.LINK_METHODS, compare.LINK_LESSONS),
              "## 5. So với mạng xã hội lớn", "", *table(compare.REAL_HEAD, compare.REAL),
              compare.REAL_NOTE + " Nguồn và chi tiết: [so-sanh-he-thong-thuc-te.md](so-sanh-he-thong-thuc-te.md). Kết quả chạy thử các thuật toán đó: [so-sanh-app-lon.md](so-sanh-app-lon.md).", ""]
    body = "\n".join(lines).rstrip() + "\n"
    OUT.write_text(body.replace("<b>", "**").replace("</b>", "**"), encoding="utf-8", newline="\n")


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # pyright: ignore[reportAttributeAccessIssue]
    if "--chi-viet" not in sys.argv:
        JSON.write_text(json.dumps(measure_all(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        print("Đã ghi", JSON.relative_to(ROOT))
    write_doc(compare.load())
    print("Đã ghi", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
