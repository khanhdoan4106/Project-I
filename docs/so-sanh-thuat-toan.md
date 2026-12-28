# So sánh các thuật toán

Tạo lại bằng `python scripts/compare_methods.py` (xem các bước ở đầu tệp đó). Số liệu gốc nằm ở `data/so-sanh.json`.

## 1. Chọn thuật toán nào?

| Bạn cần | Nên dùng | Vì sao |
|---|---|---|
| Chia mạng thành vài khối lớn để nhìn toàn cảnh | Louvain | Vẫn khớp nhóm thật 97% khi một nửa số quan hệ nối ngẫu nhiên |
| Tìm các nhóm nhỏ, tách nhau khá rõ | Lan truyền nhãn | Khớp nhóm thật của com-DBLP 0,47, Louvain chỉ 0,02 |
| Chọn vài người để truyền tin | PageRank hoặc Degree | 10 người đứng đầu PageRank là bạn của 4.037 trên 4.039 người ở mạng Facebook |
| Tìm người giữ cho mạng không bị vỡ | Betweenness | Trên Facebook, chỉ xoá 1% số người đứng đầu thì nhóm lớn nhất chỉ còn 58,9% |
| Xếp hạng khi có thể có tài khoản ảo | Degree, hoặc lọc tài khoản trước | Thêm 5 bạn ảo: Degree đưa người thường lên hạng 178, Betweenness lên tận hạng 9 |
| Gợi ý bạn và nói được lý do | Adamic–Adar | Chỉ ra được bạn chung là ai, tỉ lệ trúng gần cao nhất |
| Gợi ý cho người mới, còn ít bạn | Đi ngẫu nhiên | Trên ego-Twitter trúng 60%, Adamic–Adar 49%; hai mạng kia thì gần như ngang nhau |

## 2. Tìm cộng đồng

Độ khớp nhóm thật (F1): ghép mỗi nhóm thật với cộng đồng khớp nhất rồi lấy trung bình, 1 là khớp hoàn toàn.

### Khi các nhóm lẫn vào nhau

Mạng tự tạo gồm 10 nhóm, mỗi nhóm 50 người, trung bình 10 lần. Cột đầu là tỉ lệ quan hệ nối ngẫu nhiên.

| Nối ngẫu nhiên | Louvain | Lan truyền nhãn |
|---|---|---|
| 10% | 1,000 | 0,997 |
| 20% | 1,000 | 0,993 |
| 30% | 0,993 | 0,988 |
| 40% | 0,977 | 0,935 |
| 50% | 0,968 | 0,304 |
| 60% | 0,734 | 0,182 |
| 70% | 0,400 | 0,182 |

Khi một nửa số quan hệ nối ngẫu nhiên, Louvain vẫn khớp **97%**, lan truyền nhãn chỉ còn **30%**. Louvain xét cả mạng để tăng modularity; lan truyền nhãn chỉ nhìn bạn bè xung quanh, nên khi ranh giới mờ, một nhãn dễ tràn ra khắp mạng. Khi 70% số quan hệ nối ngẫu nhiên, cả hai đều kém (40% và 18%).

### Khi có rất nhiều nhóm nhỏ

Mạng tự tạo gồm các nhóm 5 người quen nhau hết, nối thành vòng.

| Số nhóm thật | Louvain: số nhóm | Lan truyền nhãn: số nhóm | Louvain: F1 | Lan truyền nhãn: F1 |
|---|---|---|---|---|
| 5 | 5,0 | 4,9 | 1,000 | 0,987 |
| 10 | 10,0 | 9,9 | 1,000 | 0,993 |
| 20 | 20,0 | 19,8 | 1,000 | 0,993 |
| 40 | 20,0 | 39,7 | 0,667 | 0,995 |
| 80 | 40,0 | 79,7 | 0,667 | 0,997 |
| 160 | 40,0 | 159,0 | 0,400 | 0,996 |
| 320 | 80,0 | 317,1 | 0,400 | 0,994 |

Với 320 nhóm nhỏ, lan truyền nhãn tìm ra trung bình **317** nhóm, Louvain chỉ **80**. Đáp án đúng có Q = 0,906, còn cách gộp của Louvain có Q = 0,965: mạng càng lớn thì gộp các nhóm nhỏ lại càng làm Q tăng, nên Louvain gộp dù sai.

### Trên mạng thật

Lan truyền nhãn lấy trung bình 3 lần chạy. Đoán bừa là F1 khi giữ cỡ nhóm nhưng xáo trộn người. Thời gian đo khi chạy nhiều việc cùng lúc nên chỉ để tham khảo.

| Mạng | Thuật toán | Số cộng đồng | Lớn nhất | Modularity | F1 | Đoán bừa | Giây |
|---|---|---|---|---|---|---|---|
| Karate Club | Louvain | 4 | 13 | 0,416 | 0,779 | 0,441 | 0,0 |
| Karate Club | Lan truyền nhãn | 3 | 16 | 0,370 | 0,893 | 0,515 | 0,0 |
| Facebook | Louvain | 16 | 548 | 0,835 | – | – | 0,4 |
| Facebook | Lan truyền nhãn | 75 | 497 | 0,813 | – | – | 0,2 |
| ego-Twitter | Louvain | 84 | 14.782 | 0,789 | – | – | 5,2 |
| ego-Twitter | Lan truyền nhãn | 1.027 | 22.076 | 0,732 | – | – | 12,6 |
| com-DBLP | Louvain | 530 | 27.940 | 0,809 | 0,023 | 0,013 | 13,1 |
| com-DBLP | Lan truyền nhãn | 46.663 | 3.567 | 0,616 | 0,466 | 0,160 | 61,9 |

com-DBLP: Louvain có modularity cao hơn (0,81 so với 0,62) nhưng khớp nhóm thật kém hơn (0,023 so với 0,466). Nhóm nhỏ thì đoán bừa cũng dễ khớp hơn, nhưng lan truyền nhãn vẫn vượt xa mức đoán bừa 0,160.

### Mạnh, yếu và hợp khi nào

| Thuật toán | Mạnh ở đâu | Yếu ở đâu | Vì sao | Hợp khi nào |
|---|---|---|---|---|
| Louvain | Chịu được mạng nhiều quan hệ lẫn lộn; chạy lại ra cùng kết quả | Gộp các nhóm nhỏ khi mạng lớn | Tối đa modularity, một con số tính trên cả mạng | Nhìn toàn cảnh; nhóm lớn, ranh giới không rõ |
| Lan truyền nhãn | Tìm được nhóm nhỏ dù mạng lớn | Mỗi lần chạy một khác; dễ gộp gần hết mạng khi ranh giới mờ | Mỗi người chỉ theo số đông bạn bè, không có mục tiêu chung | Nhóm nhỏ, các thành viên quen nhau gần hết |

### Rút ra

- Modularity cao không có nghĩa là chia đúng. Có nhãn thật thì phải đối chiếu với nhãn.
- Chọn theo cỡ nhóm và độ rõ của ranh giới: nhóm lớn hoặc lẫn lộn thì dùng Louvain, nhóm nhỏ và tách rõ thì dùng lan truyền nhãn.
- Cả hai xếp mỗi người vào đúng một nhóm, trong khi ngoài đời một người thường thuộc nhiều nhóm.

## 3. Đo ảnh hưởng

### Thử đánh lừa bằng bạn ảo

Lấy 20 người có số bạn ở khoảng giữa trong mạng Facebook 500 người, thêm bạn ảo cho từng người rồi xem hạng ở giữa (trung vị).

| Số bạn ảo | Degree | Closeness | Betweenness | PageRank |
|---|---|---|---|---|
| 0 | 253 | 179 | 237 | 281 |
| 5 | 178 | 89 | 9 | 52 |
| 10 | 125 | 58 | 7 | 9 |
| 20 | 74 | 33 | 7 | 3 |
| 50 | 15 | 13 | 4 | 2 |

Chỉ với 5 bạn ảo, hạng của một người bình thường ở Betweenness nhảy từ **237** lên **9**, PageRank từ **281** lên **52**, còn Degree chỉ từ 253 lên 178. Bạn ảo chỉ quen đúng một người: mọi đường đi tới họ phải qua người đó, và họ dồn cả điểm PageRank cho người đó. Tới 50 bạn ảo thì độ đo nào cũng bị đánh lừa.

### Mỗi việc hợp với một độ đo

| Độ đo | Tin tới, p = 0,01 | Tin tới, p = 0,05 | R khi xoá dần | Trên ego-Twitter |
|---|---|---|---|---|
| Degree | 303,9 | 2.158,9 | 0,295 | gần như ngay |
| Closeness | 111,7 | 1.987,7 | 0,202 | khoảng 7 giờ |
| Betweenness | 247,1 | 2.198,6 | 0,104 | khoảng 22 giờ |
| PageRank | 246,9 | 2.231,6 | 0,255 | 1,5 giây |
| Ngẫu nhiên | 96,1 | 2.039,0 | 0,452 | – |

Mạng Facebook. Tin tới: số người biết tin trung bình khi bắt đầu từ 10 người, p là xác suất kể tin. R càng thấp nghĩa là xoá theo cách đó làm mạng vỡ càng nhanh. Cột cuối là thời gian tính đủ trên 81.306 người, Closeness và Betweenness là ước tính.

Khi p = 0,05, chọn theo Closeness còn kém hơn chọn ngẫu nhiên. 10 người đứng đầu Closeness đứng gần nhau: bạn của họ chỉ gồm **2.146** người, còn 10 người đứng đầu PageRank rải ra 8 cộng đồng và có tới **4.037** người bạn. Lưu ý: bộ dữ liệu này ghép từ mạng bạn bè quanh 10 người, nên con số cuối cao một phần là do cách lấy dữ liệu.

### Mạnh, yếu và hợp khi nào

| Thuật toán | Mạnh ở đâu | Yếu ở đâu | Vì sao | Hợp khi nào |
|---|---|---|---|---|
| Degree | Nhanh nhất, dễ hiểu; mỗi bạn ảo chỉ cộng thêm 1 | Không biết bạn bè là ai, nằm ở đâu | Chỉ đếm số bạn | Cần câu trả lời nhanh; truyền tin khi tin khó lan (p nhỏ) |
| Closeness | Cho biết ai tới được mọi người qua ít bước nhất | Chậm; những người đứng đầu hay ở cùng một chỗ | Người ở gần một điểm trung tâm đều có điểm cao | Chọn đúng một người ở giữa mạng, không hợp để chọn cả nhóm |
| Betweenness | Tìm đúng người nối các nhóm | Chậm nhất; dễ bị bạn ảo đánh lừa | Đếm số đường ngắn nhất đi qua từng người | Tìm điểm yếu của mạng, người kết nối hai nhóm |
| PageRank | Nhanh; người đứng đầu rải ở nhiều nhóm | Bạn ảo dồn điểm được; bản đang dùng bỏ qua hướng theo dõi | Mỗi người chia đều điểm của mình cho bạn bè | Xếp hạng mạng lớn, chọn nhóm người truyền tin |

### Rút ra

- "Ảnh hưởng" không có một định nghĩa chung: truyền tin và giữ mạng liền nhau cần hai độ đo khác nhau.
- Độ đo phức tạp hơn không phải lúc nào cũng tốt hơn: với p = 0,01, Degree đơn giản lại truyền tin xa nhất.
- Muốn dùng trên mạng xã hội thật phải lọc tài khoản ảo trước, hoặc xét thêm tín hiệu khác như X làm.

## 4. Gợi ý kết bạn

Giấu 10% số quan hệ rồi gợi ý 10 người cho mỗi người thử. Trúng là có ít nhất một người bạn bị giấu nằm trong 10 gợi ý.

Mọi người:

| Cách gợi ý | Facebook (300 người) | ego-Twitter (300 người) | com-DBLP (300 người) |
|---|---|---|---|
| Đi ngẫu nhiên | 87,3% | 79,0% | 79,7% |
| Adamic–Adar | 86,3% | 74,3% | 78,7% |
| Số bạn chung | 84,0% | 71,3% | 74,0% |
| Jaccard | 80,0% | 56,3% | 71,3% |
| Người nhiều bạn nhất | 20,3% | 4,0% | 0,0% |

| Đi ngẫu nhiên so với Adamic–Adar | Facebook | ego-Twitter | com-DBLP |
|---|---|---|---|
| Bỏ bước thứ ba, chỉ đi 2 bước | 87,0% | 75,0% | 79,0% |
| Số người chỉ đi ngẫu nhiên trúng | 5 | 19 | 5 |
| Số người chỉ Adamic–Adar trúng | 2 | 5 | 2 |
| Không còn bạn chung với bạn bị giấu | 2 | 3 | 39 |
| Trong đó đi ngẫu nhiên trúng | 0 | 0 | 0 |
| Mili giây cho mỗi người | 7,4 so với 1,6 | 67,0 so với 6,3 | 1,4 so với 0,3 |

Người còn tối đa 5 bạn:

| Cách gợi ý | Facebook (180 người) | ego-Twitter (300 người) | com-DBLP (300 người) |
|---|---|---|---|
| Đi ngẫu nhiên | 64,4% | 59,7% | 78,3% |
| Adamic–Adar | 62,2% | 49,3% | 76,7% |
| Số bạn chung | 59,4% | 43,7% | 75,3% |
| Jaccard | 35,6% | 15,0% | 68,3% |
| Người nhiều bạn nhất | 27,2% | 1,7% | 0,0% |

| Đi ngẫu nhiên so với Adamic–Adar | Facebook | ego-Twitter | com-DBLP |
|---|---|---|---|
| Bỏ bước thứ ba, chỉ đi 2 bước | 62,8% | 50,3% | 76,7% |
| Số người chỉ đi ngẫu nhiên trúng | 8 | 36 | 11 |
| Số người chỉ Adamic–Adar trúng | 4 | 5 | 6 |
| Không còn bạn chung với bạn bị giấu | 19 | 39 | 36 |
| Trong đó đi ngẫu nhiên trúng | 0 | 1 | 0 |
| Mili giây cho mỗi người | 3,1 so với 0,4 | 20,6 so với 0,8 | 0,5 so với 0,1 |

### Mạnh, yếu và hợp khi nào

| Thuật toán | Mạnh ở đâu | Yếu ở đâu | Vì sao | Hợp khi nào |
|---|---|---|---|---|
| Số bạn chung | Đơn giản, giải thích được ngay | Người quen rộng dễ được gợi ý cho tất cả | Bạn chung nào cũng tính như nhau | Cần cách làm dễ hiểu nhất |
| Jaccard | Không ưu ái người nhiều bạn | Kém nhất trong các cách dùng bạn chung, nhất là với người ít bạn | Chia cho tổng số bạn nên hay chọn người cũng rất ít bạn | Tìm hai người có vòng bạn bè giống nhau |
| Adamic–Adar | Trúng gần cao nhất, vẫn chỉ ra được bạn chung | Không gợi ý được ai nếu không có bạn chung | Bạn chung ít bạn được tính điểm cao hơn, vì quen người đó là dấu hiệu rõ hơn | Lựa chọn mặc định cho mạng bạn bè |
| Đi ngẫu nhiên | Trúng cao nhất; hơn rõ với người ít bạn ở ego-Twitter | Chậm hơn nhiều lần, khó giải thích hơn; hai người không có bạn chung thì vẫn gần như không tìm ra | Đi 3 bước nên tính cả những đường nối dài hơn bạn chung | Người còn ít bạn, chấp nhận chạy lâu hơn |
| Người nhiều bạn nhất | Không cần biết gì về người dùng | Gần như không trúng khi mạng lớn | Ai cũng nhận cùng một danh sách | Chỉ khi người dùng chưa có bạn nào |

### Rút ra

- Bạn chung là tín hiệu mạnh: biết vòng bạn bè của một người có ích hơn nhiều so với biết ai nổi tiếng.
- Người ít bạn khó gợi ý hơn: ở Facebook và ego-Twitter, mọi cách dựa vào bạn chung đều trúng ít hẳn đi. Facebook thật còn dùng cả danh bạ và mức hoạt động.
- Chênh lệch vài phần trăm chưa nói lên điều gì vì mỗi lần chỉ thử tối đa 300 người.

## 5. So với mạng xã hội lớn

| Bài toán | Dự án | Mạng xã hội lớn | Rút ra |
|---|---|---|---|
| Tìm cộng đồng | Louvain: mỗi người một nhóm | X (SimClusters): khoảng 145.000 cộng đồng, mỗi người quan tâm được nhiều cộng đồng | 42,5% số người có nhãn ở com-DBLP thuộc từ hai nhóm trở lên, nên cần cách chia cho phép chồng nhau |
| Người ảnh hưởng | PageRank, quan hệ hai chiều như nhau | X: PageRank theo hướng theo dõi và mức tương tác | 68,3% quan hệ ở ego-Twitter chỉ một chiều; xét hướng thì 22% số người trong top 50 thay đổi |
| Gợi ý kết bạn | Bạn chung, Adamic–Adar, đi ngẫu nhiên | Facebook: bạn của bạn, người cùng nhóm, rồi dùng mô hình AI xếp hạng | Cùng xuất phát từ bạn chung; phần còn thiếu là dữ liệu hoạt động của người dùng |
| Quy mô | 317.080 người trên một máy | Snapchat: khoảng 900 triệu đỉnh, 16,8 tỉ cạnh, chạy trên nhiều máy | PageRank và Louvain còn dùng được khi mạng lớn; Closeness, Betweenness phải lấy mẫu |

Đây là so sánh về cách thiết kế theo tài liệu các công ty công bố, không phải đo xem bên nào tốt hơn, vì họ không công bố dữ liệu và kết quả đo. Nguồn và chi tiết: [so-sanh-he-thong-thuc-te.md](so-sanh-he-thong-thuc-te.md).
