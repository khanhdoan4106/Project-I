"""So các thuật toán của dự án với thuật toán mà X, Pinterest, Facebook đã công bố, trên dữ liệu lớn của mạng xã hội thật.

- Chia cộng đồng (com-DBLP, com-Youtube): Louvain, lan truyền nhãn, phỏng theo SimClusters của X.
- Ai sẽ được đăng lại nhiều (Higgs Twitter): xếp hạng bằng dữ liệu trước một mốc, chấm bằng lượt đăng lại sau mốc đó.
- Nên theo dõi ai (Higgs Twitter): đếm người quen chung, Adamic–Adar, Who to Follow của Twitter.
- Gợi ý kết bạn (com-Youtube): Adamic–Adar, đi 3 bước, Pixie của Pinterest.
- Khoảng cách trung bình: cách Facebook dùng so với BFS.
Số liệu ghi vào data/so-sanh-app.json, nhận xét lấy từ web/compare_apps.py, ghép thành docs/so-sanh-app-lon.md.

Cách chạy (từ thư mục gốc của repo, mất khoảng 20–30 phút, cần khoảng 4 GB bộ nhớ trống):
    python scripts/download_large.py
    python scripts/compare_apps.py
    python scripts/compare_apps.py --chi-viet     # chỉ viết lại tài liệu từ số liệu đã có
"""

import gzip
import json
import random
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from sna.compare import group_match  # noqa: E402
from sna.distance import average_distance, reach_curve  # noqa: E402
from sna.follow import best, follow_adamic_adar, follower_counts, read_follows, visits, who_to_follow  # noqa: E402
from sna.graph import Graph  # noqa: E402
from sna.io import load_graph, read_edges  # noqa: E402
from sna.labelprop import label_propagation  # noqa: E402
from sna.linkpred import adamic_adar, pixie_scores, suggest, suggest_walk  # noqa: E402
from sna.louvain import louvain  # noqa: E402
from sna.pagerank import directed_pagerank  # noqa: E402
from sna.simclusters import interested_in, known_for, similar_people  # noqa: E402
from sna.traversal import bfs_distances  # noqa: E402
from web import compare_apps as notes  # noqa: E402

DATA = ROOT / "data"
RAW = DATA / "raw"
JSON = DATA / "so-sanh-app.json"
OUT = ROOT / "docs" / "so-sanh-app-lon.md"
NETS = {"Facebook": DATA / "facebook_combined.txt", "ego-Twitter": RAW / "twitter_combined.txt",
        "com-DBLP": RAW / "com-dblp.ungraph.txt", "com-Youtube": RAW / "com-youtube.ungraph.txt"}
FOLLOWS = RAW / "higgs-social_network.edgelist.gz"
ACTIVITY = RAW / "higgs-activity_time.txt.gz"
WORKERS = 3                                  # moi tien trinh can toi hon 1 GB
TOP = 10
FEW = 5
SEEDS = (11, 12, 13)
PEOPLE = 200                                 # so nguoi thu moi lan giau canh, cho moi nhom
INTERACTION = 10                             # mot lan tuong tac nang gap 10 lan mot luot theo doi


# ---------------------------------------------------------------- 1. cong dong
def real_groups(name, g):
    # bo nhom duoi 3 nguoi nhu SNAP va bo cac dong trung nhau
    path = str(NETS[name]).replace("ungraph", "all.cmty")
    with open(path, encoding="utf-8") as f:
        groups = dict.fromkeys(frozenset(g.id_of[x] for x in line.split()) for line in f)
    return [r for r in groups if len(r) >= 3]


def community_trial(name, method):
    g = load_graph(NETS[name])
    n = g.num_vertices()
    t0 = time.perf_counter()
    if method == notes.SIM:
        follows = [list(s) for s in g.adj]                        # ban be thi coi nhu theo doi nhau
        label = known_for(similar_people(follows), random.Random(0))
        joined = interested_in(follows, label)
    else:
        label = louvain(g) if method == notes.LOUVAIN else label_propagation(g, random.Random(0))
        joined = [{c} for c in label]
    seconds = time.perf_counter() - t0
    groups, mixed = {}, {}
    other = random.Random(0).sample(range(n), n)                  # doi cho moi nguoi, giu nguyen co nhom
    for u, cs in enumerate(joined):
        for c in cs:
            groups.setdefault(c, set()).add(u)
            mixed.setdefault(c, set()).add(other[u])
    real = real_groups(name, g)
    labelled = Counter(u for r in real for u in r)
    big = [c for c in groups.values() if len(c) >= 3]
    where = Counter(u for c in big for u in c if u in labelled)
    return {"n": n, "m": g.num_edges(), "real": len(real), "real_many": sum(x > 1 for x in labelled.values()) / len(labelled),
            "groups": len(big), "largest": max(map(len, big)), "many": sum(x > 1 for x in where.values()) / len(labelled),
            **group_match(real, groups.values()), "f1_random": group_match(real, mixed.values())["f1"], "seconds": seconds}


# ---------------------------------------------------------------- 2. ai se duoc dang lai nhieu
def influence_trial(day):
    """Xếp hạng bằng dữ liệu trước ngày day tháng 7/2012, chấm bằng số người đăng lại từ ngày đó trở đi."""
    follows, id_of = read_follows(FOLLOWS)
    n = len(follows)
    cut = datetime(2012, 7, day, tzinfo=timezone.utc).timestamp()
    before = [Counter() for _ in range(n)]                        # before[a][b]: so lan a dang lai, tra loi, nhac toi b
    fans = [set() for _ in range(n)]
    with gzip.open(ACTIVITY, "rt", encoding="utf-8") as f:
        for a, b, when, kind in map(str.split, f):
            if a == b:
                continue
            if int(when) < cut:
                before[id_of[a]][id_of[b]] += 1
            elif kind == "RT":
                fans[id_of[b]].add(id_of[a])
    truth = [len(s) for s in fans]
    met = [0] * n
    for row in before:
        for v in row:
            met[v] += 1
    scores = {notes.FOLLOWERS: follower_counts(follows), notes.MET: met, notes.PR_FOLLOW: directed_pagerank(follows, tol=1e-5)}
    # nhu user-cred-v2 cua X: canh theo doi va canh tuong tac nam chung mot do thi
    mixed = [Counter(dict.fromkeys(row, 1)) for row in follows]
    follows = None
    for u, row in enumerate(before):
        for v, k in row.items():
            mixed[u][v] += INTERACTION * k
    nodes, weight = [list(c) for c in mixed], [list(c.values()) for c in mixed]
    mixed = None
    scores[notes.PR_X] = directed_pagerank(nodes, weight, tol=1e-5)
    scores[notes.KNOWN] = truth
    total = sum(truth)
    out = {"day": day, "total": total, "share": {}}
    for name, s in scores.items():
        order = sorted(range(n), key=lambda v: (-s[v], v))[:1000]
        out["share"][name] = {str(k): sum(truth[v] for v in order[:k]) / total for k in (10, 100, 1000)}
    return out


# ---------------------------------------------------------------- 3. nen theo doi ai
def follow_trial(seed):
    """Giấu 10% lượt theo dõi, gợi ý 10 người cho từng người thử."""
    rnd = random.Random(seed)
    follows, _ = read_follows(FOLLOWS)
    n = len(follows)
    lost = {}
    for u, row in enumerate(follows):
        keep = [v for v in row if rnd.random() >= 0.1]
        if len(keep) < len(row):
            lost[u] = set(row) - set(keep)
            follows[u] = keep
    fans = [[] for _ in range(n)]
    for u, row in enumerate(follows):
        for v in row:
            fans[v].append(u)
    popular = {v: len(fans[v]) for v in sorted(range(n), key=lambda v: (-len(fans[v]), v))[:5000]}

    def shared(u):
        return Counter(v for w in follows[u] for v in follows[w])

    def closure(u):
        back = set(fans[u])
        return {v: c for v, c in shared(u).items() if v in back}

    methods = {notes.MCM: shared, notes.AA: lambda u: follow_adamic_adar(follows, u), notes.WTF: lambda u: who_to_follow(follows, u, rnd),
               notes.PPR: lambda u: visits(follows, u, rnd), notes.CLOSURE: closure, notes.POPULAR: lambda u: popular}
    return ask(lost, lambda u: len(follows[u]), methods, lambda score, u: best(score, follows, u, TOP), rnd)


def ask(lost, degree, methods, pick, rnd):
    out = {}
    for few in (False, True):
        pool = [u for u in sorted(lost) if degree(u) > 0 and (not few or degree(u) <= FEW)]
        chosen = rnd.sample(pool, PEOPLE)
        out["few" if few else "all"] = rows = {}
        for name, f in methods.items():
            hits, ms = [], []
            for u in chosen:
                t0 = time.perf_counter()
                found = pick(f(u), u)
                ms.append(1000 * (time.perf_counter() - t0))
                hits.append(not lost[u].isdisjoint(found))
            rows[name] = {"hits": hits, "ms": ms}
    return out


def pooled(jobs):
    """Gộp các lần thử: tỉ lệ trúng, thời gian trung bình và lâu nhất."""
    runs = [job.result() for job in jobs]
    out = {}
    for group in ("all", "few"):
        rows = {}
        for name in runs[0][group]:
            hits = [h for r in runs for h in r[group][name]["hits"]]
            ms = [x for r in runs for x in r[group][name]["ms"]]
            rows[name] = {"hit": sum(hits) / len(hits), "ms": sum(ms) / len(ms), "ms_max": max(ms),
                          "by_seed": [sum(r[group][name]["hits"]) / PEOPLE for r in runs]}
        out[group] = rows
    out["people"] = PEOPLE * len(runs)
    return out


# ---------------------------------------------------------------- 4. goi y ket ban
def friend_trial(seed):
    rnd = random.Random(seed)
    rest, lost = Graph(), {}
    for a, b in read_edges(NETS["com-Youtube"]):
        u, v = rest.add_vertex(a), rest.add_vertex(b)
        if rnd.random() < 0.1:
            lost.setdefault(u, set()).add(v)
            lost.setdefault(v, set()).add(u)
        else:
            rest.adj[u].add(v)
            rest.adj[v].add(u)
    friends = [list(s) for s in rest.adj]
    methods = {notes.AA: lambda u: [v for v, _ in suggest(rest, u, adamic_adar, TOP)],
               notes.WALK: lambda u: [v for v, _ in suggest_walk(rest, u, TOP)],
               notes.PIXIE: lambda u: best(pixie_scores(friends, u, rnd), friends, u, TOP)}
    return ask(lost, rest.degree, methods, lambda found, u: found, rnd)


# ---------------------------------------------------------------- 5. khoang cach trung binh
def distance_trial(name):
    g = load_graph(NETS[name])
    n = g.num_vertices()
    rnd = random.Random(0)
    sources = range(n) if n < 10000 else rnd.sample(range(n), 40)
    t0 = time.perf_counter()
    exact = [sum(bfs_distances(g, s)) / (n - 1) for s in sources]
    t1 = time.perf_counter()
    curve = reach_curve(g, rnd.sample(range(n), 1000), rnd)
    t2 = time.perf_counter()
    return {"net": name, "n": n, "sources": len(sources), "bfs": sum(exact) / len(exact), "bfs_s": t1 - t0,
            "sketch": average_distance(curve), "sketch_s": t2 - t1, "hops": len(curve) - 1}


def measure_all():
    with ProcessPoolExecutor(WORKERS, max_tasks_per_child=1) as pool:        # xong mot viec thi tra lai bo nho
        influence = [pool.submit(influence_trial, day) for day in (4, 5)]
        comms = {(name, m): pool.submit(community_trial, name, m) for name in ("com-DBLP", "com-Youtube")
                 for m in (notes.LOUVAIN, notes.LABELS, notes.SIM)}
        follow = [pool.submit(follow_trial, seed) for seed in SEEDS]
        friend = [pool.submit(friend_trial, seed) for seed in SEEDS]
        dist = [pool.submit(distance_trial, name) for name in NETS]
        return {"communities": [{"net": a, "method": m, **job.result()} for (a, m), job in comms.items()],
                "influence": [job.result() for job in influence], "follow": pooled(follow), "friend": pooled(friend),
                "distance": [job.result() for job in dist]}


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # pyright: ignore[reportAttributeAccessIssue]
    if "--chi-viet" not in sys.argv:
        JSON.write_text(json.dumps(measure_all(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        print("Đã ghi", JSON.relative_to(ROOT))
    OUT.write_text(notes.document(notes.load()), encoding="utf-8", newline="\n")
    print("Đã ghi", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
