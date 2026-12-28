"""Độ bền của mạng khi mất dần một số người."""


def largest_component_curve(g, order):
    """Xoá người theo thứ tự order; phần tử i là cỡ thành phần lớn nhất sau khi xoá i người đầu.

    Làm ngược: bắt đầu từ mạng đã xoá hết rồi thêm từng người trở lại, gộp nhóm bằng
    Union-Find. Cả đường cong chỉ tốn gần O(n + m), không phải duyệt lại mạng sau mỗi lần xoá.
    """
    n = g.num_vertices()
    parent = list(range(n))
    size = [1] * n

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]    # nen duong di
            x = parent[x]
        return x

    removed = set(order)
    present = [False] * n
    largest = 0

    def add(u):
        nonlocal largest
        present[u] = True
        largest = max(largest, 1)
        for v in g.adj[u]:
            if present[v]:
                a, b = find(u), find(v)
                if a != b:
                    if size[a] < size[b]:
                        a, b = b, a
                    parent[b] = a            # gop nhom nho vao nhom lon
                    size[a] += size[b]
                    largest = max(largest, size[a])

    for u in range(n):
        if u not in removed:
            add(u)
    curve = [largest]
    for u in reversed(order):
        add(u)
        curve.append(largest)
    return curve[::-1]


def robustness_index(curve):
    """Chỉ số R: trung bình tỉ lệ thành phần lớn nhất qua các lần xoá (xoá hết mạng). Cao hơn là bền hơn."""
    n = len(curve) - 1
    return sum(curve[1:]) / (n * n) if n else 0.0
