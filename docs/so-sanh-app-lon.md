# So với thuật toán của mạng xã hội lớn

Tạo lại bằng `python scripts/download_large.py` rồi `python scripts/compare_apps.py`. Số liệu gốc nằm ở `data/so-sanh-app.json`. Phần so sánh về cách thiết kế nằm ở [so-sanh-he-thong-thuc-te.md](so-sanh-he-thong-thuc-te.md).

Các thuật toán của X, Pinterest, Facebook được viết lại theo tài liệu họ công bố rồi chạy trên cùng dữ liệu với thuật toán của dự án. Hai mạng mới:

- **Higgs Twitter**: 456.626 tài khoản, 14.855.819 lượt theo dõi có hướng, kèm 563.069 lượt đăng lại, trả lời, nhắc tên có ghi thời gian (1–7/7/2012).
- **com-Youtube**: 1.134.890 người, 2.987.624 quan hệ bạn bè, có nhóm do người dùng tự lập làm nhãn. Tệp nhãn có 16.386 dòng, bỏ nhóm dưới 3 người còn 8.385 (đúng số SNAP công bố), bỏ tiếp nhóm trùng nhau còn 8.236.

## 1. Tìm cộng đồng

Khớp nhóm thật là F1 trung bình của hai chiều (nhóm thật với nhóm tìm được khớp nhất, và ngược lại), chỉ xét nhóm từ 3 người. Đoán bừa là khi giữ cỡ nhóm nhưng xáo trộn người. Ở nhiều nhóm là tỉ lệ người có nhãn được xếp vào từ hai nhóm trở lên.

| Mạng | Thuật toán | Số nhóm | Khớp nhóm thật | Đoán bừa | Ở nhiều nhóm | Giây |
|---|---|---|---|---|---|---|
| com-DBLP | Louvain | 530 | 0,171 | 0,047 | 0,0% | 16 |
| com-DBLP | Lan truyền nhãn | 35.195 | 0,337 | 0,128 | 0,0% | 68 |
| com-DBLP | Theo SimClusters (X) | 14.265 | 0,380 | 0,103 | 12,8% | 15 |
| com-DBLP | Nhóm thật | 13.423 | – | – | 42,4% | – |
| com-Youtube | Louvain | 9.599 | 0,069 | 0,062 | 0,0% | 56 |
| com-Youtube | Lan truyền nhãn | 66.952 | 0,140 | 0,120 | 0,0% | 178 |
| com-Youtube | Theo SimClusters (X) | 9.954 | 0,191 | 0,050 | 31,4% | 72 |
| com-Youtube | Nhóm thật | 8.236 | – | – | 37,5% | – |

Cách phỏng theo X khớp nhóm thật tốt nhất ở cả hai mạng: ở com-Youtube được **0,19**, lan truyền nhãn 0,14, Louvain 0,07. Đây cũng là cách duy nhất cho một người ở nhiều nhóm (31% số người có nhãn ở com-Youtube, thực tế là 37%). Ở com-Youtube, Louvain và lan truyền nhãn chỉ nhỉnh hơn đoán bừa (0,06 và 0,12): nhóm do người dùng tự lập không nhất thiết là những người quen nhau, nên chỉ nhìn ai quen ai thì khó tìm ra.

## 2. Ai sẽ được đăng lại nhiều?

Mạng Higgs Twitter. Xếp hạng chỉ bằng dữ liệu trước 0 giờ ngày 4/7 (hoặc 5/7) theo giờ quốc tế, rồi xem những người đứng đầu nhận bao nhiêu phần trăm lượt đăng lại từ đó tới hết ngày 7/7. Mỗi người đăng lại của cùng một tài khoản chỉ tính một lần. PageRank kiểu X gộp lượt theo dõi và lượt tương tác vào một đồ thị, một lần tương tác nặng gấp 10 lần một lượt theo dõi (tự chọn; thử gấp 100 lần thì kết quả gần như không đổi). Dòng cuối là mức cao nhất có thể đạt.

| Xếp hạng theo | Đoán từ 4/7: top 10 | top 100 | top 1.000 | Đoán từ 5/7: top 10 | top 100 | top 1.000 |
|---|---|---|---|---|---|---|
| Số người theo dõi | 7,7% | 20,1% | 44,3% | 2,0% | 11,4% | 38,3% |
| Số người từng tương tác | 8,6% | 16,5% | 27,7% | 3,6% | 14,2% | 35,5% |
| PageRank theo dõi | 6,3% | 17,3% | 39,6% | 1,5% | 8,5% | 33,6% |
| PageRank kiểu X | 7,8% | 17,5% | 40,0% | 2,2% | 10,5% | 38,1% |
| Biết trước kết quả | 13,3% | 33,4% | 64,0% | 9,3% | 30,8% | 64,3% |

Chỉ nhìn trước ngày công bố (4/7), 100 người đứng đầu theo **số người theo dõi** nhận 20,1% số lượt đăng lại sau đó, hơn mọi cách khác. Sau ngày công bố thì **số người từng tương tác** đoán tốt hơn: 14,2% so với 11,4%. Thêm tương tác vào PageRank như X làm thì tốt hơn PageRank chỉ xét theo dõi (10,5% so với 8,5%), nhưng ở cả hai mốc, cách đếm đơn giản phù hợp vẫn đoán trúng hơn.

## 3. Nên theo dõi ai?

Mạng Higgs Twitter. Giấu 10% lượt theo dõi rồi gợi ý 10 người cho 600 người thử (3 lần giấu khác nhau). Trúng là có ít nhất một người bị giấu nằm trong 10 gợi ý. Người ít bạn là người còn theo dõi tối đa 5 tài khoản.

| Cách gợi ý | Mọi người | Người ít bạn | Mili giây trung bình | Mili giây lâu nhất |
|---|---|---|---|---|
| Adamic–Adar | 40,2% | 18,5% | 2,1 | 30 |
| Đếm người quen chung | 37,5% | 18,0% | 1,5 | 23 |
| Người đang theo dõi mình | 32,3% | 7,5% | 0,6 | 7 |
| Who to Follow (Twitter) | 30,0% | 21,0% | 46,7 | 73 |
| PageRank cá nhân hoá | 23,8% | 18,5% | 9,2 | 16 |
| Nhiều người theo dõi nhất | 14,3% | 8,8% | 1,3 | 3 |

Đo trên dữ liệu có sẵn thì **Adamic–Adar** trúng nhiều nhất (40%), Who to Follow của Twitter chỉ 30%. Với người mới theo dõi vài tài khoản thì hai cách gần như ngang nhau (18,5% và 21,0%). Twitter thử trên người dùng thật thì ngược lại: SALSA được theo dõi nhiều hơn khoảng 1,8 lần so với đếm người quen chung. Hai cách đo khác nhau: ở đây chỉ tính những người đã được theo dõi sẵn, còn Twitter đo xem người dùng có bấm theo dõi gợi ý mới hay không.

## 4. Gợi ý kết bạn trên mạng 1,1 triệu người

Mạng com-Youtube, cũng giấu 10% quan hệ và thử 600 người.

| Cách gợi ý | Mọi người | Người ít bạn | Mili giây trung bình | Mili giây lâu nhất |
|---|---|---|---|---|
| Đi ngẫu nhiên 3 bước | 24,8% | 26,2% | 214,9 | 1.482 |
| Pixie (Pinterest) | 22,8% | 25,8% | 11,1 | 28 |
| Adamic–Adar | 15,8% | 17,7% | 12,9 | 155 |

Pixie dùng số bước cố định nên người đông bạn cũng không phải chờ lâu: lâu nhất **28** mili giây, còn đi 3 bước tính đủ có lúc mất **1,5** giây. Tỉ lệ trúng: Pixie 22,8%, đi 3 bước 24,8%, Adamic–Adar 15,8%. Mạng này ít bạn chung hơn Facebook nên chỉ nhìn bạn chung là chưa đủ.

## 5. Hai người bất kỳ cách nhau bao xa?

BFS chạy từ mọi người ở Facebook, từ 40 người chọn ngẫu nhiên ở các mạng lớn. Thời gian đo khi chạy nhiều việc cùng lúc nên chỉ để tham khảo.

| Mạng | Số người | BFS | Cách của Facebook | Lệch | Giây: BFS | Giây: Facebook |
|---|---|---|---|---|---|---|
| Facebook | 4.039 | 3,69 | 3,64 | 1,5% | 46 (4.039 lần) | 1 |
| ego-Twitter | 81.306 | 3,90 | 3,90 | 0,2% | 8 (40 lần) | 6 |
| com-DBLP | 317.080 | 6,92 | 6,76 | 2,4% | 13 (40 lần) | 21 |
| com-Youtube | 1.134.890 | 5,49 | 5,36 | 2,5% | 46 (40 lần) | 97 |

Hai người bất kỳ ở com-Youtube cách nhau trung bình **5,5** bước, còn ở Facebook thật (1,59 tỉ người, năm 2016) là **4,57** bước, tức là qua khoảng 3,6 người trung gian. Cách của Facebook cho kết quả gần đúng với BFS; trên một máy thì chưa nhanh hơn BFS lấy mẫu, nhưng mỗi người chỉ cần trao đổi với bạn mình nên dễ chia ra nhiều máy.

## 6. Mạnh, yếu và hợp khi nào

| Thuật toán | Mạnh ở đâu | Yếu ở đâu | Vì sao | Hợp khi nào |
|---|---|---|---|---|
| Theo SimClusters (X) | Cho một người ở nhiều nhóm; khớp nhóm thật tốt nhất trong ba cách | Người ít được theo dõi không được xếp nhóm trực tiếp; phải chọn ngưỡng | Hai người có chung người theo dõi thì cùng nhóm, kể cả khi không quen nhau | Mạng theo dõi, cần biết một người quan tâm những chủ đề nào |
| PageRank kiểu X | Tốt hơn PageRank chỉ xét theo dõi | Tính lâu; vẫn thua cách đếm phù hợp (số người theo dõi hoặc số người từng tương tác) | Người được tương tác nhiều nhận thêm điểm từ người khác | Có dữ liệu tương tác và muốn tính cả việc ai là người tương tác |
| Who to Follow (Twitter) | Twitter đo trên người dùng thật thì hơn đếm người quen chung | Thử trên dữ liệu có sẵn thì thua Adamic–Adar, trừ người mới theo dõi vài tài khoản; chậm hơn | Chỉ hỏi ý kiến 500 người gần mình nhất rồi cho họ bỏ phiếu | Mạng có hướng rất lớn, giữ cả mạng trong bộ nhớ |
| Pixie (Pinterest) | Thời gian gần như cố định dù người đó có bao nhiêu bạn | Kết quả mỗi lần chạy hơi khác nhau | Số bước đi được chia sẵn cho từng người bạn | Phải trả lời ngay khi người dùng mở ứng dụng |
| Đếm khoảng cách (Facebook) | Ra khoảng cách của mọi người trong một lượt, dễ chia cho nhiều máy | Chỉ gần đúng; tốn bộ nhớ cho bản ghi của từng người | Mỗi bước gộp bản ghi với bạn bè thay vì chạy BFS từ từng người | Mạng hàng trăm triệu người, không chạy BFS từ mọi người được |

### Rút ra

- Thuật toán của app lớn không phải lúc nào cũng trúng nhiều hơn. Pixie và cách đếm khoảng cách của Facebook có giá trị ở chỗ khác: vẫn chạy được khi mạng rất lớn.
- Cách đo quyết định kết luận: Who to Follow thua khi thử trên dữ liệu có sẵn nhưng thắng khi Twitter cho người dùng thật dùng thử.
- Với bài toán đơn giản thì cách đơn giản là mốc so sánh khó thua: đếm số người theo dõi hoặc số người từng tương tác đoán lượt đăng lại tốt hơn PageRank.
- Hai điểm nên học từ X: cho một người ở nhiều cộng đồng, và xét cả tương tác chứ không chỉ quan hệ.

### Giới hạn của phần so sánh này

- Đây là bản viết lại theo tài liệu công bố, không phải mã đang chạy của các công ty. Bước chia nhóm của SimClusters được thay bằng lan truyền nhãn có trọng số; Pixie vốn dùng cho mạng ảnh và bảng của Pinterest, ở đây chạy trên mạng bạn bè.
- Những con số như số bước đi, xác suất quay về, trọng số của tương tác phần lớn không được công bố nên phải tự chọn.
- Higgs Twitter chỉ gồm người nói về một sự kiện trong một tuần của năm 2012, không đại diện cho cả Twitter.
- Hệ thống thật còn dùng nội dung bài viết, lịch sử hoạt động và mô hình học máy, những thứ không có trong dữ liệu công khai.

## Nguồn

- X, SimClusters: https://github.com/twitter/the-algorithm/blob/main/src/scala/com/twitter/simclusters_v2/README.md
- X, mã nguồn trang For You (user-cred-v2): https://github.com/xai-org/x-algorithm
- Twitter, WTF: The Who to Follow Service at Twitter (WWW 2013): https://web.stanford.edu/~rezab/papers/wtf_overview.pdf
- Pinterest, Pixie (WWW 2018): https://arxiv.org/abs/1711.07601
- Facebook, Three and a half degrees of separation (2016): https://research.facebook.com/blog/2016/2/three-and-a-half-degrees-of-separation/
- Dữ liệu Higgs Twitter: https://snap.stanford.edu/data/higgs-twitter.html
- Dữ liệu com-Youtube: https://snap.stanford.edu/data/com-Youtube.html
