# Báo cáo thực nghiệm

Báo cáo tổng hợp kết quả chạy các thuật toán tự cài đặt trên hai bộ dữ liệu: Karate Club (34 người, 78 cạnh) và Facebook của SNAP (4.039 người, 88.234 cạnh). Số liệu chi tiết nằm trong [thoi-gian-chay.md](thoi-gian-chay.md) và [so-sanh-xep-hang.md](so-sanh-xep-hang.md).

## 1. Độ chính xác

Mọi thuật toán đều được đối chiếu với NetworkX trong bộ test (`pytest`):

- BFS, đường đi ngắn nhất, thành phần liên thông: khoảng cách và số thành phần trùng NetworkX trên đồ thị ngẫu nhiên.
- Degree, Closeness, Betweenness, PageRank: giá trị từng người lệch NetworkX dưới 10⁻⁶ trên Karate Club.
- Modularity: trùng hàm modularity của NetworkX.
- Louvain trên Karate Club: 4 cộng đồng, modularity 0,4156 (mục tiêu ≥ 0,41); ghép về 2 phe thì 32/34 người đúng phe thật.

## 2. Mạng Facebook

- Cả mạng liên thông (1 thành phần), bậc trung bình 43,7, mật độ 0,0108.
- Người 107 có nhiều bạn nhất (1.045 người, khoảng 26% cả mạng).
- Louvain chia được 16 cộng đồng, modularity 0,835: mạng có cấu trúc cộng đồng rất rõ.

## 3. So sánh các độ đo

Tương quan hạng Spearman giữa các độ đo:

| | Degree | Closeness | Betweenness | PageRank |
|---|---|---|---|---|
| Karate: Degree | 1 | 0,895 | 0,905 | 0,979 |
| Facebook: Degree | 1 | 0,430 | 0,788 | 0,838 |
| Facebook: Closeness | 0,430 | 1 | 0,479 | 0,234 |

Nhận xét:

- Trên Karate Club, bốn độ đo gần như đồng thuận (Spearman ≥ 0,82); Degree và PageRank có cùng top 5.
- Trên Facebook, Degree, Betweenness và PageRank vẫn khá giống nhau (0,76–0,84), còn Closeness khác hẳn (0,23–0,48).
- Ở phần đầu bảng, các độ đo tách nhau nhiều hơn: trong top 50, Degree chỉ chung 9 người với Betweenness và 15 người với PageRank.
- Closeness và Betweenness đưa lên những người làm "cầu nối" dù ít bạn: người 58 chỉ có 12 bạn nhưng đứng thứ 2 về Closeness và thứ 9 về Betweenness, vì nối những cộng đồng lớn với nhau.

## 4. Người nhiều bạn nhất có phải người ảnh hưởng nhất?

| Mạng | Người nhiều bạn nhất | Degree | Closeness | Betweenness | PageRank |
|---|---|---|---|---|---|
| Karate Club | 33 (17 bạn) | 1 | 3 | 2 | 1 |
| Facebook | 107 (1.045 bạn) | 1 | 1 | 1 | 2 |

Câu trả lời là **gần đúng ở đỉnh bảng, nhưng không đúng với phần còn lại**:

- Người nhiều bạn nhất luôn nằm trong top 3 của mọi độ đo trên cả hai mạng. Trên Facebook, người 107 đứng đầu ba độ đo và thứ 2 về PageRank (sau người 3437, người có bạn bè quan trọng hơn).
- Nhưng ngoài vài người đứng đầu, nhiều bạn không đồng nghĩa với quan trọng: top 50 theo Degree và theo Betweenness chỉ trùng 18%. Những người ít bạn nhưng đứng ở vị trí cầu nối giữa các cộng đồng có ảnh hưởng lớn tới việc thông tin đi qua mạng.

## 5. Thời gian chạy

| Thuật toán | Facebook, 4.039 người |
|---|---|
| Degree | < 0,1 giây |
| PageRank | 0,2 giây |
| Louvain | 0,4 giây |
| Closeness | khoảng 1,5–2 phút |
| Betweenness | khoảng 3,5 phút |

Closeness và Betweenness phải chạy BFS từ mọi đỉnh (O(n·m)) nên chậm hơn các thuật toán khác hàng trăm lần. Đây là giới hạn chính khi muốn chạy trên mạng lớn hơn.

## 6. Kết luận

- Tất cả thuật toán tự cài đặt đều cho kết quả khớp NetworkX.
- Louvain tìm được cấu trúc cộng đồng rõ trên cả hai mạng và gần như tách đúng hai phe thật của Karate Club.
- Các độ đo đồng thuận về vài người đứng đầu, nhưng khác nhau đáng kể ở phần còn lại; Closeness và Betweenness làm nổi bật những người làm cầu nối mà Degree bỏ sót.
