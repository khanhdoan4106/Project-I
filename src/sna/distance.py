"""Ước lượng khoảng cách trung bình giữa hai người, theo cách Facebook công bố năm 2016."""

SKETCHES = 64                                # so ban ghi nho cua moi nguoi
BITS = 32                                    # so bit cua moi ban ghi


def sketch(rnd):
    """Bản ghi ban đầu: mỗi phần bật đúng một bit, bit thứ i có xác suất 1 / 2^(i+1)."""
    x = 0
    for j in range(SKETCHES):
        i = 0
        while i < BITS - 1 and rnd.random() < 0.5:
            i += 1
        x |= 1 << (j * BITS + i)
    return x


def count_people(x):
    """Đoán số người đã gộp vào bản ghi: càng đông thì bit 0 thấp nhất càng ở xa."""
    total = 0
    for j in range(SKETCHES):
        part = x >> (j * BITS) & (1 << BITS) - 1
        total += (~part & part + 1).bit_length() - 1        # vi tri bit 0 thap nhat
    return 2 ** (total / SKETCHES) / 0.77351


def reach_curve(g, people, rnd, max_hops=60):
    """Số người trung bình mà people tới được trong 0, 1, 2... bước.

    Mỗi bước, ai cũng gộp (OR) bản ghi của mình với bản ghi của bạn bè, nên chỉ duyệt hết các cạnh một lần.
    """
    now = [sketch(rnd) for _ in range(g.num_vertices())]
    curve = [sum(count_people(now[u]) for u in people) / len(people)]
    for _ in range(max_hops):
        after = []
        for u, x in enumerate(now):
            for v in g.adj[u]:
                x |= now[v]
            after.append(x)
        if after == now:
            break
        now = after
        curve.append(sum(count_people(now[u]) for u in people) / len(people))
    return curve


def average_distance(curve):
    """Khoảng cách trung bình suy ra từ reach_curve: cộng dồn (số bước) x (số người mới tới thêm)."""
    return sum(h * (curve[h] - curve[h - 1]) for h in range(1, len(curve))) / (curve[-1] - curve[0])
