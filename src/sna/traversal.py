"""Duyệt đồ thị: BFS, DFS, đường đi ngắn nhất và thành phần liên thông."""

from collections import deque


def bfs_order(g, s):
    visited = [False] * g.num_vertices()
    visited[s] = True
    q = deque([s])
    order = []
    while q:
        u = q.popleft()
        order.append(u)
        for v in g.adj[u]:
            if not visited[v]:
                visited[v] = True    # danh dau ngay khi dua vao hang doi
                q.append(v)
    return order


def bfs_distances(g, s):
    dist = [-1] * g.num_vertices()   # -1 nghia la chua toi duoc
    dist[s] = 0
    q = deque([s])
    while q:
        u = q.popleft()
        for v in g.adj[u]:
            if dist[v] == -1:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def shortest_path(g, s, t):
    parent = [-1] * g.num_vertices()
    visited = [False] * g.num_vertices()
    visited[s] = True
    q = deque([s])
    while q:
        u = q.popleft()
        if u == t:
            break                        # dung som khi toi dich
        for v in g.adj[u]:
            if not visited[v]:
                visited[v] = True
                parent[v] = u            # ghi nho ai dan toi v
                q.append(v)
    if not visited[t]:
        return None                      # khong lien thong
    path = [t]
    while path[-1] != s:
        path.append(parent[path[-1]])    # di nguoc ve nguon
    return path[::-1]


def dfs_order(g, s):
    visited = [False] * g.num_vertices()
    stack = [s]
    order = []
    while stack:
        u = stack.pop()
        if visited[u]:
            continue                 # mot dinh co the bi day vao nhieu lan
        visited[u] = True
        order.append(u)
        for v in g.adj[u]:
            if not visited[v]:
                stack.append(v)
    return order


def connected_components(g):
    comp = [-1] * g.num_vertices()   # ma thanh phan cua moi dinh
    c = 0
    for s in range(g.num_vertices()):
        if comp[s] != -1:
            continue                 # da thuoc thanh phan truoc do
        comp[s] = c
        stack = [s]
        while stack:
            u = stack.pop()
            for v in g.adj[u]:
                if comp[v] == -1:
                    comp[v] = c
                    stack.append(v)
        c += 1
    return comp, c
