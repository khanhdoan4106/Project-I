"""Đọc dữ liệu đồ thị từ file."""

from .graph import Graph


def read_edges(path):
    edges = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue                 # bo dong trong va dong chu thich
            a, b = line.split()[:2]      # chi lay 2 cot dau
            edges.append((a, b))
    return edges


def load_graph(path):
    g = Graph()
    for a, b in read_edges(path):
        g.add_edge(a, b)
    return g


def read_edge_list(path):
    """Đọc file "u v" (u, v là số nguyên) và đếm các dòng bị bỏ qua.

    Dùng để kiểm tra dữ liệu tải về. Tên đỉnh giữ dạng chuỗi giống load_graph.
    Các dòng bị bỏ qua:
    - blank: dòng trống
    - comment: dòng bắt đầu bằng #
    - malformed: không đúng 2 cột hoặc không phải số nguyên
    - self_loop: cạnh tự nối (u == v)
    - duplicate: cạnh đã đọc rồi (kể cả khi đảo chiều, vd "1 2" và "2 1")

    Trả về (graph, stats).
    """
    graph = Graph()
    skipped = {"blank": 0, "comment": 0, "malformed": 0, "self_loop": 0, "duplicate": 0}
    lines_read = 0

    with open(path, encoding="utf-8") as f:
        for line in f:
            lines_read += 1
            line = line.strip()
            if not line:
                skipped["blank"] += 1
                continue
            if line.startswith("#"):
                skipped["comment"] += 1
                continue

            parts = line.split()
            if len(parts) != 2:
                skipped["malformed"] += 1
                continue
            try:
                int(parts[0]), int(parts[1])
            except ValueError:
                skipped["malformed"] += 1
                continue

            a, b = parts
            if a == b:
                skipped["self_loop"] += 1
                continue
            if a in graph.id_of and b in graph.id_of and graph.id_of[b] in graph.adj[graph.id_of[a]]:
                skipped["duplicate"] += 1
                continue
            graph.add_edge(a, b)

    stats = {
        "lines_read": lines_read,
        "skipped": skipped,
        "nodes": graph.num_vertices(),
        "edges": graph.num_edges(),
    }
    return graph, stats
