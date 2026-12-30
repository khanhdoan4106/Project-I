"""Phần "Với mạng xã hội lớn": số liệu đo sẵn (data/so-sanh-app.json) và nhận xét.

Trang So sánh trên web và tài liệu docs/so-sanh-app-lon.md dùng chung các nhận xét này.
"""

import json
from pathlib import Path

from .compare import pct, vn

LOUVAIN, LABELS, SIM = "Louvain", "Lan truyền nhãn", "Theo SimClusters (X)"
FOLLOWERS, MET, KNOWN = "Số người theo dõi", "Số người từng tương tác", "Biết trước kết quả"
PR_FOLLOW, PR_X = "PageRank theo dõi", "PageRank kiểu X"
MCM, AA, CLOSURE, POPULAR = "Đếm người quen chung", "Adamic–Adar", "Người đang theo dõi mình", "Nhiều người theo dõi nhất"
PPR, WTF = "PageRank cá nhân hoá", "Who to Follow (Twitter)"
WALK, PIXIE = "Đi ngẫu nhiên 3 bước", "Pixie (Pinterest)"
FACEBOOK_2016 = 4.57                         # trung binh cua 1,59 ti nguoi, Facebook cong bo thang 2/2016


def load():
    path = Path(__file__).resolve().parent.parent / "data" / "so-sanh-app.json"
    return json.loads(path.read_text(encoding="utf-8"))


def comm(d, net, method):
    return next(r for r in d["communities"] if (r["net"], r["method"]) == (net, method))


def day(d, x):
    return next(r for r in d["influence"] if r["day"] == x)["share"]


# ------------------------------------------------------------------ bảng số liệu, dùng cho cả web và tài liệu
COMMUNITY_HEAD = ["Mạng", "Thuật toán", "Số nhóm", "Khớp nhóm thật", "Đoán bừa", "Ở nhiều nhóm", "Giây"]
INFLUENCE_HEAD = ["Xếp hạng theo", "Đoán từ 4/7: top 10", "top 100", "top 1.000", "Đoán từ 5/7: top 10", "top 100", "top 1.000"]
SPEED_HEAD = ["Cách gợi ý", "Mọi người", "Người ít bạn", "Mili giây trung bình", "Mili giây lâu nhất"]
DISTANCE_HEAD = ["Mạng", "Số người", "BFS", "Cách của Facebook", "Lệch", "Giây: BFS", "Giây: Facebook"]


def community_rows(d):
    rows = []
    for net in ("com-DBLP", "com-Youtube"):
        for m in (LOUVAIN, LABELS, SIM):
            r = comm(d, net, m)
            rows.append([net, m, vn(r["groups"]), vn(r["f1"], 3), vn(r["f1_random"], 3), pct(r["many"], 1), vn(r["seconds"])])
        rows.append([net, "Nhóm thật", vn(r["real"]), "–", "–", pct(r["real_many"], 1), "–"])
    return rows


def influence_rows(d):
    return [[name, *(pct(day(d, x)[name][k], 1) for x in (4, 5) for k in ("10", "100", "1000"))]
            for name in (FOLLOWERS, MET, PR_FOLLOW, PR_X, KNOWN)]


def hit_rows(part):
    return [[m, pct(part["all"][m]["hit"], 1), pct(part["few"][m]["hit"], 1), vn(part["all"][m]["ms"], 1), vn(part["all"][m]["ms_max"])]
            for m in sorted(part["all"], key=lambda m: -part["all"][m]["hit"])]


def distance_rows(d):
    return [[r["net"], vn(r["n"]), vn(r["bfs"], 2), vn(r["sketch"], 2), pct(abs(r["sketch"] / r["bfs"] - 1), 1),
             f"{vn(r['bfs_s'])} ({vn(r['sources'])} lần)", vn(r["sketch_s"])] for r in d["distance"]]


def choices(d):
    """Các dòng thêm vào bảng Chọn thuật toán nào."""
    tube, friend = comm(d, "com-Youtube", SIM), d["friend"]["all"]
    return [
        ["Cho một người ở nhiều cộng đồng", SIM, f"Khớp nhóm thật của com-Youtube {vn(tube['f1'], 2)}, Louvain {vn(comm(d, 'com-Youtube', LOUVAIN)['f1'], 2)}"],
        ["Gợi ý thật nhanh trên mạng rất lớn", PIXIE, f"Trên com-Youtube lâu nhất {vn(friend[PIXIE]['ms_max'])} mili giây một người, đi 3 bước tính đủ tới {vn(friend[WALK]['ms_max'] / 1000, 1)} giây"],
        ["Đoán ai sẽ được đăng lại nhiều", "Số người theo dõi; khi chuyện đã nóng thì số người từng tương tác", "Trên Higgs Twitter, ở mỗi mốc thời gian cách này đều đoán trúng hơn PageRank"],
    ]


# ------------------------------------------------------------------ nhận xét
def app_notes(d):
    tube = {m: comm(d, "com-Youtube", m) for m in (LOUVAIN, LABELS, SIM)}
    dblp = {m: comm(d, "com-DBLP", m) for m in (LOUVAIN, LABELS, SIM)}
    first, second = day(d, 4), day(d, 5)
    follow, friend = d["follow"], d["friend"]
    youtube = next(r for r in d["distance"] if r["net"] == "com-Youtube")
    return {
        "communities": f"Cách phỏng theo X khớp nhóm thật tốt nhất ở cả hai mạng: ở com-Youtube được <b>{vn(tube[SIM]['f1'], 2)}</b>, lan truyền nhãn "
                       f"{vn(tube[LABELS]['f1'], 2)}, Louvain {vn(tube[LOUVAIN]['f1'], 2)}. Đây cũng là cách duy nhất cho một người ở nhiều nhóm "
                       f"({pct(tube[SIM]['many'])} số người có nhãn ở com-Youtube, thực tế là {pct(tube[SIM]['real_many'])}). "
                       f"Ở com-Youtube, Louvain và lan truyền nhãn chỉ nhỉnh hơn đoán bừa ({vn(tube[LOUVAIN]['f1_random'], 2)} và {vn(tube[LABELS]['f1_random'], 2)}): "
                       "nhóm do người dùng tự lập không nhất thiết là những người quen nhau, nên chỉ nhìn ai quen ai thì khó tìm ra.",
        "influence": f"Chỉ nhìn trước ngày công bố (4/7), 100 người đứng đầu theo <b>số người theo dõi</b> nhận {pct(first[FOLLOWERS]['100'], 1)} số lượt đăng lại sau đó, "
                     f"hơn mọi cách khác. Sau ngày công bố thì <b>số người từng tương tác</b> đoán tốt hơn: {pct(second[MET]['100'], 1)} so với {pct(second[FOLLOWERS]['100'], 1)}. "
                     f"Thêm tương tác vào PageRank như X làm thì tốt hơn PageRank chỉ xét theo dõi ({pct(second[PR_X]['100'], 1)} so với {pct(second[PR_FOLLOW]['100'], 1)}), "
                     f"nhưng ở cả hai mốc, cách đếm đơn giản phù hợp vẫn đoán trúng hơn.",
        "follow": f"Đo trên dữ liệu có sẵn thì <b>Adamic–Adar</b> trúng nhiều nhất ({pct(follow['all'][AA]['hit'])}), Who to Follow của Twitter chỉ {pct(follow['all'][WTF]['hit'])}. "
                  f"Với người mới theo dõi vài tài khoản thì hai cách gần như ngang nhau ({pct(follow['few'][AA]['hit'], 1)} và {pct(follow['few'][WTF]['hit'], 1)}). "
                  "Twitter thử trên người dùng thật thì ngược lại: SALSA được theo dõi nhiều hơn khoảng 1,8 lần so với đếm người quen chung. "
                  "Hai cách đo khác nhau: ở đây chỉ tính những người đã được theo dõi sẵn, còn Twitter đo xem người dùng có bấm theo dõi gợi ý mới hay không.",
        "friend": f"Pixie dùng số bước cố định nên người đông bạn cũng không phải chờ lâu: lâu nhất <b>{vn(friend['all'][PIXIE]['ms_max'])}</b> mili giây, "
                  f"còn đi 3 bước tính đủ có lúc mất <b>{vn(friend['all'][WALK]['ms_max'] / 1000, 1)}</b> giây. "
                  f"Tỉ lệ trúng: Pixie {pct(friend['all'][PIXIE]['hit'], 1)}, đi 3 bước {pct(friend['all'][WALK]['hit'], 1)}, Adamic–Adar {pct(friend['all'][AA]['hit'], 1)}. "
                  "Mạng này ít bạn chung hơn Facebook nên chỉ nhìn bạn chung là chưa đủ.",
        "distance": f"Hai người bất kỳ ở com-Youtube cách nhau trung bình <b>{vn(youtube['bfs'], 1)}</b> bước, còn ở Facebook thật (1,59 tỉ người, năm 2016) là <b>{vn(FACEBOOK_2016, 2)}</b> bước, "
                    "tức là qua khoảng 3,6 người trung gian. Cách của Facebook cho kết quả gần đúng với BFS; trên một máy thì chưa nhanh hơn BFS lấy mẫu, "
                    "nhưng mỗi người chỉ cần trao đổi với bạn mình nên dễ chia ra nhiều máy.",
    }


APP_METHODS = [
    [SIM, "Cho một người ở nhiều nhóm; khớp nhóm thật tốt nhất trong ba cách", "Người ít được theo dõi không được xếp nhóm trực tiếp; phải chọn ngưỡng",
     "Hai người có chung người theo dõi thì cùng nhóm, kể cả khi không quen nhau", "Mạng theo dõi, cần biết một người quan tâm những chủ đề nào"],
    [PR_X, "Tốt hơn PageRank chỉ xét theo dõi", "Tính lâu; vẫn thua cách đếm phù hợp (số người theo dõi hoặc số người từng tương tác)",
     "Người được tương tác nhiều nhận thêm điểm từ người khác", "Có dữ liệu tương tác và muốn tính cả việc ai là người tương tác"],
    [WTF, "Twitter đo trên người dùng thật thì hơn đếm người quen chung", "Thử trên dữ liệu có sẵn thì thua Adamic–Adar, trừ người mới theo dõi vài tài khoản; chậm hơn",
     "Chỉ hỏi ý kiến 500 người gần mình nhất rồi cho họ bỏ phiếu", "Mạng có hướng rất lớn, giữ cả mạng trong bộ nhớ"],
    [PIXIE, "Thời gian gần như cố định dù người đó có bao nhiêu bạn", "Kết quả mỗi lần chạy hơi khác nhau",
     "Số bước đi được chia sẵn cho từng người bạn", "Phải trả lời ngay khi người dùng mở ứng dụng"],
    ["Đếm khoảng cách (Facebook)", "Ra khoảng cách của mọi người trong một lượt, dễ chia cho nhiều máy", "Chỉ gần đúng; tốn bộ nhớ cho bản ghi của từng người",
     "Mỗi bước gộp bản ghi với bạn bè thay vì chạy BFS từ từng người", "Mạng hàng trăm triệu người, không chạy BFS từ mọi người được"],
]
APP_LESSONS = [
    "Thuật toán của app lớn không phải lúc nào cũng trúng nhiều hơn. Pixie và cách đếm khoảng cách của Facebook có giá trị ở chỗ khác: vẫn chạy được khi mạng rất lớn.",
    "Cách đo quyết định kết luận: Who to Follow thua khi thử trên dữ liệu có sẵn nhưng thắng khi Twitter cho người dùng thật dùng thử.",
    "Với bài toán đơn giản thì cách đơn giản là mốc so sánh khó thua: đếm số người theo dõi hoặc số người từng tương tác đoán lượt đăng lại tốt hơn PageRank.",
    "Hai điểm nên học từ X: cho một người ở nhiều cộng đồng, và xét cả tương tác chứ không chỉ quan hệ.",
]
APP_LIMITS = [
    "Đây là bản viết lại theo tài liệu công bố, không phải mã đang chạy của các công ty. Bước chia nhóm của SimClusters được thay bằng lan truyền nhãn có trọng số; "
    "Pixie vốn dùng cho mạng ảnh và bảng của Pinterest, ở đây chạy trên mạng bạn bè.",
    "Những con số như số bước đi, xác suất quay về, trọng số của tương tác phần lớn không được công bố nên phải tự chọn.",
    "Higgs Twitter chỉ gồm người nói về một sự kiện trong một tuần của năm 2012, không đại diện cho cả Twitter.",
    "Hệ thống thật còn dùng nội dung bài viết, lịch sử hoạt động và mô hình học máy, những thứ không có trong dữ liệu công khai.",
]
SOURCES = [
    ("X, SimClusters", "https://github.com/twitter/the-algorithm/blob/main/src/scala/com/twitter/simclusters_v2/README.md"),
    ("X, mã nguồn trang For You (user-cred-v2)", "https://github.com/xai-org/x-algorithm"),
    ("Twitter, WTF: The Who to Follow Service at Twitter (WWW 2013)", "https://web.stanford.edu/~rezab/papers/wtf_overview.pdf"),
    ("Pinterest, Pixie (WWW 2018)", "https://arxiv.org/abs/1711.07601"),
    ("Facebook, Three and a half degrees of separation (2016)", "https://research.facebook.com/blog/2016/2/three-and-a-half-degrees-of-separation/"),
    ("Dữ liệu Higgs Twitter", "https://snap.stanford.edu/data/higgs-twitter.html"),
    ("Dữ liệu com-Youtube", "https://snap.stanford.edu/data/com-Youtube.html"),
]


# ------------------------------------------------------------------ ghép thành tài liệu
def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|---" * len(head) + "|"] + ["| " + " | ".join(map(str, r)) + " |" for r in rows] + [""]


def document(d):
    text = app_notes(d)
    lines = ["# So với thuật toán của mạng xã hội lớn", "",
             "Tạo lại bằng `python scripts/download_large.py` rồi `python scripts/compare_apps.py`. Số liệu gốc nằm ở `data/so-sanh-app.json`. "
             "Phần so sánh về cách thiết kế nằm ở [so-sanh-he-thong-thuc-te.md](so-sanh-he-thong-thuc-te.md).", "",
             "Các thuật toán của X, Pinterest, Facebook được viết lại theo tài liệu họ công bố rồi chạy trên cùng dữ liệu với thuật toán của dự án. Hai mạng mới:", "",
             "- **Higgs Twitter**: 456.626 tài khoản, 14.855.819 lượt theo dõi có hướng, kèm 563.069 lượt đăng lại, trả lời, nhắc tên có ghi thời gian (1–7/7/2012).",
             "- **com-Youtube**: 1.134.890 người, 2.987.624 quan hệ bạn bè, có nhóm do người dùng tự lập làm nhãn. Tệp nhãn có 16.386 dòng, bỏ nhóm dưới 3 người còn 8.385 "
             "(đúng số SNAP công bố), bỏ tiếp nhóm trùng nhau còn 8.236.", "",
             "## 1. Tìm cộng đồng", "",
             "Khớp nhóm thật là F1 trung bình của hai chiều (nhóm thật với nhóm tìm được khớp nhất, và ngược lại), chỉ xét nhóm từ 3 người. "
             "Đoán bừa là khi giữ cỡ nhóm nhưng xáo trộn người. Ở nhiều nhóm là tỉ lệ người có nhãn được xếp vào từ hai nhóm trở lên.", "",
             *table(COMMUNITY_HEAD, community_rows(d)), text["communities"], "",
             "## 2. Ai sẽ được đăng lại nhiều?", "",
             "Mạng Higgs Twitter. Xếp hạng chỉ bằng dữ liệu trước 0 giờ ngày 4/7 (hoặc 5/7) theo giờ quốc tế, rồi xem những người đứng đầu nhận bao nhiêu phần trăm lượt đăng lại từ đó tới hết ngày 7/7. "
             "Mỗi người đăng lại của cùng một tài khoản chỉ tính một lần. PageRank kiểu X gộp lượt theo dõi và lượt tương tác vào một đồ thị, một lần tương tác nặng gấp 10 lần một lượt theo dõi (tự chọn; thử gấp 100 lần thì kết quả gần như không đổi). Dòng cuối là mức cao nhất có thể đạt.", "",
             *table(INFLUENCE_HEAD, influence_rows(d)), text["influence"], "",
             "## 3. Nên theo dõi ai?", "",
             f"Mạng Higgs Twitter. Giấu 10% lượt theo dõi rồi gợi ý 10 người cho {vn(d['follow']['people'])} người thử (3 lần giấu khác nhau). Trúng là có ít nhất một người bị giấu nằm trong 10 gợi ý. "
             "Người ít bạn là người còn theo dõi tối đa 5 tài khoản.", "",
             *table(SPEED_HEAD, hit_rows(d["follow"])), text["follow"], "",
             "## 4. Gợi ý kết bạn trên mạng 1,1 triệu người", "",
             f"Mạng com-Youtube, cũng giấu 10% quan hệ và thử {vn(d['friend']['people'])} người.", "",
             *table(SPEED_HEAD, hit_rows(d["friend"])), text["friend"], "",
             "## 5. Hai người bất kỳ cách nhau bao xa?", "",
             "BFS chạy từ mọi người ở Facebook, từ 40 người chọn ngẫu nhiên ở các mạng lớn. Thời gian đo khi chạy nhiều việc cùng lúc nên chỉ để tham khảo.", "",
             *table(DISTANCE_HEAD, distance_rows(d)), text["distance"], "",
             "## 6. Mạnh, yếu và hợp khi nào", "", *table(["Thuật toán", "Mạnh ở đâu", "Yếu ở đâu", "Vì sao", "Hợp khi nào"], APP_METHODS),
             "### Rút ra", "", *("- " + x for x in APP_LESSONS), "",
             "### Giới hạn của phần so sánh này", "", *("- " + x for x in APP_LIMITS), "",
             "## Nguồn", "", *(f"- {name}: {url}" for name, url in SOURCES)]
    return "\n".join(lines).replace("<b>", "**").replace("</b>", "**").rstrip() + "\n"
