"""Phát hiện cộng đồng: modularity và thuật toán Louvain."""


def modularity(g, comm):
    m = g.num_edges()
    if m == 0:
        return 0.0
    inside = {}                              # L_c: so canh trong nhom c (dem 2 lan)
    total = {}                               # D_c: tong bac cua nhom c
    for u in range(g.num_vertices()):
        c = comm[u]
        total[c] = total.get(c, 0) + g.degree(u)
        for v in g.adj[u]:
            if comm[v] == c:
                inside[c] = inside.get(c, 0) + 1
    return sum(inside.get(c, 0) / 2 / m - (total[c] / (2 * m)) ** 2 for c in total)


def move_nodes(wadj, loops):
    n = len(wadj)
    k = [sum(wadj[u].values()) + 2 * loops[u] for u in range(n)]   # bac co trong so
    m2 = sum(k)                              # = 2m
    comm = list(range(n))                    # moi dinh mot nhom
    if m2 == 0:
        return comm, False
    tot = k[:]                               # tong bac cua moi nhom
    any_move = False
    moved = True
    while moved:
        moved = False
        for u in range(n):
            cu = comm[u]
            links = {}                       # trong so tu u toi tung nhom lan can
            for v, w in wadj[u].items():
                links[comm[v]] = links.get(comm[v], 0) + w
            tot[cu] -= k[u]                  # tam bo u ra khoi nhom cu
            best, best_gain = cu, links.get(cu, 0) - tot[cu] * k[u] / m2
            for c, w_uc in links.items():
                gain = w_uc - tot[c] * k[u] / m2
                if gain > best_gain + 1e-12:
                    best, best_gain = c, gain
            tot[best] += k[u]
            if best != cu:
                comm[u] = best
                moved = True
                any_move = True
    return comm, any_move


def to_weighted(g):
    return [{v: 1.0 for v in g.adj[u]} for u in range(g.num_vertices())], [0.0] * g.num_vertices()


def aggregate(wadj, loops, comm):
    ids = {}
    for c in comm:
        ids.setdefault(c, len(ids))          # danh lai ma nhom 0, 1, 2, ...
    new_adj = [dict() for _ in ids]
    new_loops = [0.0] * len(ids)
    for u in range(len(wadj)):
        cu = ids[comm[u]]
        new_loops[cu] += loops[u]
        for v, w in wadj[u].items():
            cv = ids[comm[v]]
            if cu == cv:
                new_loops[cu] += w / 2       # canh trong nhom duoc duyet 2 lan
            else:
                new_adj[cu][cv] = new_adj[cu].get(cv, 0) + w
    return new_adj, new_loops, [ids[c] for c in comm]


def louvain(g):
    wadj, loops = to_weighted(g)
    member = list(range(g.num_vertices()))   # dinh goc -> sieu dinh hien tai
    while True:
        comm, moved = move_nodes(wadj, loops)
        if not moved:
            break                            # khong ai doi nhom nua thi dung
        wadj, loops, comm = aggregate(wadj, loops, comm)
        member = [comm[c] for c in member]
    return member
