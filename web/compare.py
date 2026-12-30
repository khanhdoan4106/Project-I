"""Nội dung trang So sánh: số liệu đo sẵn (data/so-sanh.json) và nhận xét về từng thuật toán.

Tài liệu docs/so-sanh-thuat-toan.md cũng lấy nhận xét từ đây nên trên web và trong tài liệu luôn giống nhau.
"""

import json
from pathlib import Path

LOUVAIN, LABELS = "Louvain", "Lan truyền nhãn"
MEASURES = ["Degree", "Closeness", "Betweenness", "PageRank"]
WALK, AA, COMMON, JACCARD, POPULAR = "Đi ngẫu nhiên", "Adamic–Adar", "Số bạn chung", "Jaccard", "Người nhiều bạn nhất"
F1_NOTE = ("Độ khớp nhóm thật (F1): ghép mỗi nhóm thật với cộng đồng khớp nhất, ghép ngược lại mỗi cộng đồng với nhóm thật khớp nhất, "
           "rồi lấy trung bình hai chiều. 1 là khớp hoàn toàn.")
METHOD_HEAD = ["Thuật toán", "Mạnh ở đâu", "Yếu ở đâu", "Vì sao", "Hợp khi nào"]


def load():
    path = Path(__file__).resolve().parent.parent / "data" / "so-sanh.json"
    return json.loads(path.read_text(encoding="utf-8"))


def vn(x, digits=0):
    return f"{x:,.{digits}f}".translate(str.maketrans(",.", ".,"))


def pct(x, digits=0):
    return vn(100 * x, digits) + "%"


def at(rows, x):
    return next(r for r in rows if r["x"] == x)


def net(d, name, method):
    return next(r for r in d["communities"] if (r["net"], r["method"]) == (name, method))


def link(d, name, few):
    return next(r for r in d["links"] if (r["net"], r["few"]) == (name, few))


# ------------------------------------------------------------------ chọn nhanh
CHOICES_HEAD = ["Bạn cần", "Nên dùng", "Vì sao"]


def choices(d):
    dblp = {m: net(d, "com-DBLP", m) for m in (LOUVAIN, LABELS)}
    twitter = link(d, "ego-Twitter", True)["hits"]
    five = next(r for r in d["fakes"] if r["count"] == 5)
    return [
        ["Chia mạng thành vài khối lớn để nhìn toàn cảnh", "Louvain",
         f"Vẫn khớp nhóm thật {pct(at(d['blur'], 0.5)[LOUVAIN]['f1'])} khi một nửa số quan hệ nối ngẫu nhiên"],
        ["Tìm các nhóm nhỏ, tách nhau khá rõ", "Lan truyền nhãn",
         f"Khớp nhóm thật của com-DBLP {vn(dblp[LABELS]['f1'], 2)}, Louvain chỉ {vn(dblp[LOUVAIN]['f1'], 2)}"],
        ["Chọn vài người để truyền tin", "PageRank hoặc Degree",
         f"10 người đứng đầu PageRank là bạn của {vn(d['seeds']['PageRank']['friends'])} trên 4.039 người ở mạng Facebook"],
        ["Tìm người giữ cho mạng không bị vỡ", "Betweenness",
         "Trên Facebook, chỉ xoá 1% số người đứng đầu thì nhóm lớn nhất chỉ còn 58,9%"],
        ["Xếp hạng khi có thể có tài khoản ảo", "Degree, hoặc lọc tài khoản trước",
         f"Thêm 5 bạn ảo: Degree đưa người thường lên hạng {vn(five['Degree'])}, Betweenness lên tận hạng {vn(five['Betweenness'])}"],
        ["Gợi ý bạn và nói được lý do", "Adamic–Adar", "Chỉ ra được bạn chung là ai, tỉ lệ trúng cao ở cả ba mạng"],
        ["Gợi ý cho người mới, còn ít bạn", "Đi ngẫu nhiên",
         f"Trên ego-Twitter trúng {pct(twitter[WALK])}, Adamic–Adar {pct(twitter[AA])}; hai mạng kia thì gần như ngang nhau"],
    ]


# ------------------------------------------------------------------ tìm cộng đồng
def community_notes(d):
    half, most, many = at(d["blur"], 0.5), at(d["blur"], 0.7), at(d["ring"], 320)
    dblp = {m: net(d, "com-DBLP", m) for m in (LOUVAIN, LABELS)}
    return {
        "blur": f"Khi một nửa số quan hệ nối ngẫu nhiên, Louvain vẫn khớp <b>{pct(half[LOUVAIN]['f1'])}</b>, lan truyền nhãn chỉ còn "
                f"<b>{pct(half[LABELS]['f1'])}</b>. Louvain xét cả mạng để tăng modularity; lan truyền nhãn chỉ nhìn bạn bè xung quanh, "
                "nên khi ranh giới mờ, một nhãn dễ tràn ra khắp mạng.",
        "ring": f"Với 320 nhóm nhỏ, lan truyền nhãn tìm ra trung bình <b>{vn(many[LABELS]['groups'])}</b> nhóm, Louvain chỉ <b>{vn(many[LOUVAIN]['groups'])}</b>. "
                f"Đáp án đúng có Q = {vn(many['truth_q'], 3)}, còn cách gộp của Louvain có Q = {vn(many[LOUVAIN]['q'], 3)}: "
                "mạng càng lớn thì gộp các nhóm nhỏ lại càng làm Q tăng, nên Louvain gộp dù sai.",
        "real": f"com-DBLP: Louvain có modularity cao hơn ({vn(dblp[LOUVAIN]['q'], 2)} so với {vn(dblp[LABELS]['q'], 2)}) nhưng khớp nhóm thật kém hơn "
                f"({vn(dblp[LOUVAIN]['f1'], 3)} so với {vn(dblp[LABELS]['f1'], 3)}). Nhóm nhỏ thì đoán bừa cũng dễ khớp hơn, "
                f"nhưng lan truyền nhãn vẫn vượt xa mức đoán bừa {vn(dblp[LABELS]['f1_random'], 3)}.",
        "rest": f"Khi 70% số quan hệ nối ngẫu nhiên, cả hai đều kém ({pct(most[LOUVAIN]['f1'])} và {pct(most[LABELS]['f1'])}).",
    }


COMMUNITY_METHODS = [
    ["Louvain", "Chịu được mạng nhiều quan hệ lẫn lộn; chạy lại ra cùng kết quả", "Gộp các nhóm nhỏ khi mạng lớn",
     "Tối đa modularity, một con số tính trên cả mạng", "Nhìn toàn cảnh; nhóm lớn, ranh giới không rõ"],
    ["Lan truyền nhãn", "Tìm được nhóm nhỏ dù mạng lớn", "Mỗi lần chạy một khác; dễ gộp gần hết mạng khi ranh giới mờ",
     "Mỗi người chỉ theo số đông bạn bè, không có mục tiêu chung", "Nhóm nhỏ, các thành viên quen nhau gần hết"],
]
COMMUNITY_LESSONS = [
    "Modularity cao không có nghĩa là chia đúng. Có nhãn thật thì phải đối chiếu với nhãn.",
    "Chọn theo cỡ nhóm và độ rõ của ranh giới: nhóm lớn hoặc lẫn lộn thì dùng Louvain, nhóm nhỏ và tách rõ thì dùng lan truyền nhãn.",
    "Cả hai xếp mỗi người vào đúng một nhóm, trong khi ngoài đời một người thường thuộc nhiều nhóm.",
]


# ------------------------------------------------------------------ đo ảnh hưởng
def influence_notes(d):
    zero, five, last = d["fakes"][0], next(r for r in d["fakes"] if r["count"] == 5), d["fakes"][-1]
    close, page = d["seeds"]["Closeness"], d["seeds"]["PageRank"]
    return {
        "fakes": f"Chỉ với 5 bạn ảo, hạng của một người bình thường ở Betweenness nhảy từ <b>{vn(zero['Betweenness'])}</b> lên <b>{vn(five['Betweenness'])}</b>, "
                 f"PageRank từ <b>{vn(zero['PageRank'])}</b> lên <b>{vn(five['PageRank'])}</b>, còn Degree chỉ từ {vn(zero['Degree'])} lên {vn(five['Degree'])}. "
                 "Bạn ảo chỉ quen đúng một người: mọi đường đi tới họ phải qua người đó, và họ dồn cả điểm PageRank cho người đó. "
                 f"Tới {last['count']} bạn ảo thì độ đo nào cũng bị đánh lừa.",
        "seeds": f"Khi p = 0,05, chọn theo Closeness còn kém hơn chọn ngẫu nhiên. 10 người đứng đầu Closeness đứng gần nhau: bạn của họ chỉ gồm <b>{vn(close['friends'])}</b> người, "
                 f"còn 10 người đứng đầu PageRank rải ra {page['groups']} cộng đồng và có tới <b>{vn(page['friends'])}</b> người bạn. "
                 "Lưu ý: bộ dữ liệu này ghép từ mạng bạn bè quanh 10 người, nên con số cuối cao một phần là do cách lấy dữ liệu.",
    }


# so nguoi biet tin, chi so R lay tu docs/mo-rong.md; thoi gian lay tu docs/mang-lon.md
INFLUENCE_HEAD = ["Độ đo", "Tin tới, p = 0,01", "Tin tới, p = 0,05", "R khi xoá dần", "Trên ego-Twitter"]
INFLUENCE_RESULTS = [
    ["Degree", "303,9", "2.158,9", "0,295", "gần như ngay"],
    ["Closeness", "111,7", "1.987,7", "0,202", "vài giờ"],
    ["Betweenness", "247,1", "2.198,6", "0,104", "hơn 10 giờ"],
    ["PageRank", "246,9", "2.231,6", "0,255", "khoảng 12 giây"],
    ["Ngẫu nhiên", "96,1", "2.039,0", "0,452", "–"],
]
INFLUENCE_CAPTION = ("Mạng Facebook. Tin tới: số người biết tin trung bình khi bắt đầu từ 10 người, p là xác suất kể tin. R càng thấp nghĩa là xoá theo cách đó làm mạng vỡ càng nhanh. "
                     "Cột cuối là thời gian tính đủ trên 81.306 người, Closeness và Betweenness là ước tính.")
INFLUENCE_METHODS = [
    ["Degree", "Nhanh nhất, dễ hiểu; mỗi bạn ảo chỉ cộng thêm 1", "Không biết bạn bè là ai, nằm ở đâu",
     "Chỉ đếm số bạn", "Cần câu trả lời nhanh; truyền tin khi tin khó lan (p nhỏ)"],
    ["Closeness", "Cho biết ai tới được mọi người qua ít bước nhất", "Chậm; những người đứng đầu hay ở cùng một chỗ",
     "Người ở gần một điểm trung tâm đều có điểm cao", "Chọn đúng một người ở giữa mạng, không hợp để chọn cả nhóm"],
    ["Betweenness", "Tìm đúng người nối các nhóm", "Chậm nhất; dễ bị bạn ảo đánh lừa",
     "Đếm số đường ngắn nhất đi qua từng người", "Tìm điểm yếu của mạng, người kết nối hai nhóm"],
    ["PageRank", "Nhanh; người đứng đầu rải ở nhiều nhóm", "Bạn ảo dồn điểm được; bản đang dùng bỏ qua hướng theo dõi",
     "Mỗi người chia đều điểm của mình cho bạn bè", "Xếp hạng mạng lớn, chọn nhóm người truyền tin"],
]
INFLUENCE_LESSONS = [
    "\"Ảnh hưởng\" không có một định nghĩa chung: truyền tin và giữ mạng liền nhau cần hai độ đo khác nhau.",
    "Độ đo phức tạp hơn không phải lúc nào cũng tốt hơn: với p = 0,01, Degree đơn giản lại truyền tin xa nhất.",
    "Muốn dùng trên mạng xã hội thật phải lọc tài khoản ảo trước, hoặc xét thêm tín hiệu khác như X làm.",
]


# ------------------------------------------------------------------ gợi ý kết bạn
def link_note(d, name):
    every, few = link(d, name, False), link(d, name, True)
    best = max(every["hits"], key=lambda m: every["hits"][m])
    walk, aa, slower = few["hits"][WALK], few["hits"][AA], every["ms"][WALK] / every["ms"][AA]
    text = (f"Cao nhất là <b>{best}</b>: {pct(every['hits'][best])} số người thử nhận được ít nhất một gợi ý đúng. Với người còn tối đa 5 bạn, "
            f"đi ngẫu nhiên trúng <b>{pct(walk)}</b>, Adamic–Adar <b>{pct(aa)}</b>, Jaccard <b>{pct(few['hits'][JACCARD])}</b>. ")
    if walk - aa > 0.05:
        text += (f"Phần hơn đến từ bước đi thứ ba: chỉ đi 2 bước thì còn {pct(few['two_steps'])}, ngang Adamic–Adar. "
                 "Bước này cộng điểm cho người nối với mình qua nhiều đường dài hơn. ")
    else:
        text += "Chênh lệch giữa đi ngẫu nhiên và Adamic–Adar ở mạng này quá nhỏ để nói cách nào hơn. "
    return text + f"Đổi lại, đi ngẫu nhiên chậm hơn Adamic–Adar khoảng {vn(slower)} lần."


LINK_METHODS = [
    ["Số bạn chung", "Đơn giản, giải thích được ngay", "Người quen rộng dễ được gợi ý cho tất cả",
     "Bạn chung nào cũng tính như nhau", "Cần cách làm dễ hiểu nhất"],
    ["Jaccard", "Không ưu ái người nhiều bạn", "Kém nhất trong các cách dùng bạn chung, nhất là với người ít bạn",
     "Chia cho tổng số bạn nên hay chọn người cũng rất ít bạn", "Tìm hai người có vòng bạn bè giống nhau"],
    ["Adamic–Adar", "Trúng nhiều ở cả ba mạng, vẫn chỉ ra được bạn chung", "Không gợi ý được ai nếu không có bạn chung",
     "Bạn chung ít bạn được tính điểm cao hơn, vì quen người đó là dấu hiệu rõ hơn", "Lựa chọn mặc định cho mạng bạn bè"],
    ["Đi ngẫu nhiên", "Hơn rõ ở ego-Twitter, nhất là với người ít bạn; ở Facebook và com-DBLP thì ngang Adamic–Adar", "Chậm hơn nhiều lần, khó giải thích hơn; hai người không có bạn chung thì vẫn hiếm khi tìm ra",
     "Đi 3 bước nên tính cả những đường nối dài hơn bạn chung", "Người còn ít bạn, chấp nhận chạy lâu hơn"],
    ["Người nhiều bạn nhất", "Không cần biết gì về người dùng", "Gần như không trúng khi mạng lớn",
     "Ai cũng nhận cùng một danh sách", "Chỉ khi người dùng chưa có bạn nào"],
]
LINK_LESSONS = [
    "Bạn chung là tín hiệu mạnh: biết vòng bạn bè của một người có ích hơn nhiều so với biết ai nổi tiếng.",
    "Người ít bạn khó gợi ý hơn: ở Facebook và ego-Twitter, mọi cách dựa vào bạn chung đều trúng ít hẳn đi. Facebook thật còn dùng cả danh bạ và mức hoạt động.",
    "Chênh lệch một, hai điểm phần trăm chưa nói lên điều gì: giấu quan hệ khác đi là thứ tự có thể đổi.",
]


# ------------------------------------------------------------------ so với mạng xã hội lớn
REAL_HEAD = ["Bài toán", "Dự án", "Mạng xã hội lớn", "Rút ra"]
REAL = [
    ["Tìm cộng đồng", "Louvain: mỗi người một nhóm", "X (SimClusters): khoảng 145.000 cộng đồng, mỗi người quan tâm được nhiều cộng đồng",
     "42,5% số người có nhãn ở com-DBLP thuộc từ hai nhóm trở lên, nên cần cách chia cho phép chồng nhau"],
    ["Người ảnh hưởng", "PageRank, quan hệ hai chiều như nhau", "X: PageRank theo hướng theo dõi và mức tương tác",
     "68,3% quan hệ ở ego-Twitter chỉ một chiều; xét hướng thì 32% số người trong top 50 thay đổi"],
    ["Gợi ý kết bạn", "Bạn chung, Adamic–Adar, đi ngẫu nhiên", "Facebook: bạn của bạn, người cùng nhóm, rồi dùng mô hình AI xếp hạng",
     "Cùng xuất phát từ bạn chung; phần còn thiếu là dữ liệu hoạt động của người dùng"],
    ["Quy mô", "1.134.890 người trên một máy", "Snapchat: khoảng 900 triệu đỉnh, 16,8 tỉ cạnh, chạy trên nhiều máy",
     "PageRank và Louvain còn dùng được khi mạng lớn; Closeness, Betweenness phải lấy mẫu"],
]
REAL_NOTE = ("Đây là so sánh về cách thiết kế theo tài liệu các công ty công bố, không phải đo xem bên nào tốt hơn, "
             "vì họ không công bố dữ liệu và kết quả đo.")
