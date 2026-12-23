# Báo cáo thực nghiệm

Báo cáo tổng hợp kết quả chạy các thuật toán tự cài đặt trên hai bộ dữ liệu: Karate Club (34 người, 78 cạnh) và Facebook của SNAP (4.039 người, 88.234 cạnh). Số liệu chi tiết nằm trong [thoi-gian-chay.md](thoi-gian-chay.md), [so-sanh-xep-hang.md](so-sanh-xep-hang.md) và [mo-rong.md](mo-rong.md).

## 1. Độ chính xác

Mọi thuật toán đều được đối chiếu với NetworkX trong bộ test (`pytest`):

- BFS, đường đi ngắn nhất, thành phần liên thông: khoảng cách và số thành phần trùng NetworkX trên đồ thị ngẫu nhiên.
- Degree, Closeness, Betweenness, PageRank: giá trị từng người lệch NetworkX dưới 10⁻⁶ trên Karate Club.
- Modularity: trùng hàm modularity của NetworkX.
- Jaccard, Adamic–Adar và cỡ thành phần lớn nhất khi xoá dần người: trùng NetworkX. Mô phỏng lan truyền được kiểm tra bằng trường hợp tính được bằng tay (p = 1 trùng các lớp BFS, đồ thị nhỏ trùng kỳ vọng lý thuyết).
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

## 5. Lan truyền thông tin, dự đoán kết bạn, độ bền của mạng

Bảng đầy đủ nằm trong [mo-rong.md](mo-rong.md).

**Lan truyền thông tin** (mô hình Independent Cascade, số người biết tin trung bình qua 1.000 lần mô phỏng):

| Cách chọn người khởi đầu | Karate, 3 người, p = 0,1 | Facebook, 10 người, p = 0,01 | Facebook, 10 người, p = 0,05 |
|---|---|---|---|
| Degree | 8,1 | 303,9 | 2.158,9 |
| Closeness | 8,0 | 111,7 | 1.987,7 |
| Betweenness | 8,1 | 247,1 | 2.198,6 |
| PageRank | 8,1 | 246,9 | 2.231,6 |
| Ngẫu nhiên | 5,4 | 96,1 | 2.039,0 |

- Khi tin khó lan (p = 0,01), bắt đầu từ 10 người nhiều bạn nhất đưa tin tới số người gấp khoảng 3 lần so với chọn ngẫu nhiên.
- Khi tin dễ lan (p = 0,05), chọn ai cũng tới được khoảng một nửa mạng, nên cách chọn không còn quan trọng nhiều.
- Chọn theo Closeness trên Facebook chỉ nhỉnh hơn ngẫu nhiên một chút, có lúc còn kém hơn: nhóm đứng đầu Closeness có cả những người ít bạn (như người 58, chỉ 12 bạn).

**Dự đoán kết bạn** (giấu 10% số cạnh rồi đoán lại, trung bình 5 lần):

- Trên Facebook, cả ba cách chấm điểm đều có AUC khoảng 0,99. Trong 1.000 cặp điểm cao nhất, Adamic–Adar đoán trúng 75,6%, số bạn chung 74,6%, Jaccard 44,6%; đoán bừa chỉ trúng 0,1%.
- Trên Karate Club, AUC chỉ 0,62–0,73. Mỗi lần chỉ giấu 8 cạnh nên con số này dao động nhiều, chỉ để tham khảo.
- AUC trên Facebook cao một phần vì hai người chọn ngẫu nhiên thường ở hai cộng đồng khác nhau, không có bạn chung nên rất dễ phân biệt.

**Độ bền của mạng** (xoá dần người, xem nhóm liên thông lớn nhất còn bao nhiêu phần trăm):

| Thứ tự xoá trên Facebook | Xoá 1% | Xoá 5% | Xoá 20% | Chỉ số R |
|---|---|---|---|---|
| Degree | 97,2% | 92,8% | 65,8% | 0,295 |
| Closeness | 76,9% | 33,5% | 33,5% | 0,202 |
| Betweenness | 58,9% | 30,1% | 17,8% | 0,104 |
| PageRank | 90,0% | 86,0% | 43,8% | 0,255 |
| Ngẫu nhiên | 99,0% | 94,5% | 78,3% | 0,452 |

- Cả hai mạng đều chịu được việc mất người ngẫu nhiên, nhưng dễ vỡ khi mất đúng người quan trọng.
- Trên Facebook, chỉ cần xoá 1% số người (40 người) có Betweenness cao nhất là nhóm lớn nhất còn 58,9%, trong khi xoá 1% người nhiều bạn nhất vẫn còn 97,2%. Người giữ mạng liền với nhau là người làm cầu nối, không phải người nhiều bạn nhất.
- Trên Karate Club, xoá theo Degree, Betweenness hay PageRank cho kết quả gần như nhau (R khoảng 0,14, so với 0,41 khi xoá ngẫu nhiên).

## 6. Thời gian chạy

| Thuật toán | Facebook, 4.039 người |
|---|---|
| Degree | < 0,1 giây |
| PageRank | 0,2 giây |
| Louvain | 0,4 giây |
| Closeness | khoảng 1,5–2 phút |
| Betweenness | khoảng 3,5 phút |

Closeness và Betweenness phải chạy BFS từ mọi đỉnh (O(n·m)) nên chậm hơn các thuật toán khác hàng trăm lần. Đây là giới hạn chính khi muốn chạy trên mạng lớn hơn.

## 7. Kết luận

- Các thuật toán đối chiếu được đều cho kết quả khớp NetworkX.
- Louvain tìm được cấu trúc cộng đồng rõ trên cả hai mạng và gần như tách đúng hai phe thật của Karate Club.
- Các độ đo đồng thuận về vài người đứng đầu, nhưng khác nhau đáng kể ở phần còn lại; Closeness và Betweenness làm nổi bật những người làm cầu nối mà Degree bỏ sót.
- Vai trò quan trọng tuỳ vào câu hỏi: muốn tin khó lan đi xa thì nên bắt đầu từ người nhiều bạn, còn muốn biết ai giữ cho mạng khỏi vỡ thì phải nhìn vào Betweenness.
