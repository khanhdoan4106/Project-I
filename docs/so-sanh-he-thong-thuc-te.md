# So sánh với các hệ thống thực tế

Phần này so cách làm của dự án với những gì X, Facebook và Snapchat đã công bố. Đây là so sánh về **cách thiết kế**, không phải đo hiệu quả trực tiếp: các công ty không công bố dữ liệu nội bộ và kết quả đo. Họ dự đoán người dùng sẽ tương tác với ai, với bài viết nào; dự án này phân tích cấu trúc của mạng. Số liệu của dự án lấy từ [mang-lon.md](mang-lon.md) và [mo-rong.md](mo-rong.md). Phần chạy thử các thuật toán của họ trên cùng dữ liệu nằm ở [so-sanh-app-lon.md](so-sanh-app-lon.md).

## 1. Tóm tắt

| Bài toán | Dự án | Hệ thống thực tế | Khác nhau chính |
|---|---|---|---|
| Tìm cộng đồng | Louvain, tối đa modularity | X: SimClusters, khoảng 145.000 cộng đồng từ 20 triệu tài khoản được theo dõi nhiều nhất [1] | Louvain xếp mỗi người vào đúng một nhóm. SimClusters cũng gán mỗi tài khoản lớn vào nhiều nhất một cộng đồng, nhưng mỗi người dùng có thể quan tâm tới nhiều cộng đồng |
| Người ảnh hưởng | PageRank vô hướng, cạnh như nhau | X: PageRank trên quan hệ theo dõi và tương tác (`user-cred-v2`) [2]; bản cũ là TweepCred [3] | X xét hướng theo dõi và mức tương tác, bản cũ còn xét tuổi tài khoản và tỉ lệ đang theo dõi / người theo dõi |
| Gợi ý kết bạn | Bạn chung, Jaccard, Adamic–Adar | Facebook: lấy bạn của bạn và người cùng nhóm, rồi dùng mô hình AI xếp hạng [4] | Facebook cũng dùng tỉ lệ bạn chung, nhưng thêm nhiều tín hiệu khác như mức hoạt động, danh bạ, lịch sử lời mời |
| | | Snapchat: mạng nơ-ron đồ thị [5] | Tìm người có vectơ đặc trưng gần nhau, không cần có bạn chung |
| Quy mô | 1.134.890 người, 2,99 triệu quan hệ, một máy | Snapchat: khoảng 900 triệu đỉnh, 16,8 tỉ cạnh, mỗi lượt chạy khoảng 12 giờ [5] | Họ chạy phân tán trên nhiều máy |

## 2. Hạn chế của dự án, có số liệu

1. **Mỗi người chỉ thuộc một cộng đồng.** Trên com-DBLP, 42,5% số người có nhãn thuộc từ hai cộng đồng trở lên, Louvain không biểu diễn được điều này.
2. **Louvain gộp nhóm quá lớn.** com-DBLP có 13.477 cộng đồng thật, một nửa có không quá 8 người, còn Louvain chỉ tìm ra 530 nhóm. Độ khớp nhóm thật (F1 trung bình hai chiều) chỉ 0,171 (nhãn ngẫu nhiên 0,047), dù modularity tới 0,809. Vậy modularity cao không có nghĩa là tìm đúng các nhóm nhỏ.
3. **Bỏ qua hướng theo dõi.** Trên ego-Twitter, 68,3% quan hệ chỉ có một chiều. PageRank vô hướng và có hướng tương quan ρ = 0,780 nhưng chỉ trùng 68% ở top 50, nên không thay thế được cho nhau.
4. **Chỉ gợi ý được người có bạn chung.** Người không có bạn thì không gợi ý được ai. Với người có từ 0 tới 5 bạn, 12–16% số bạn bị giấu không còn bạn chung nào nên chắc chắn bị bỏ sót; với người trên 20 bạn ở Facebook và ego-Twitter, tỉ lệ này dưới 1%.
5. **Closeness và Betweenness chậm.** Chạy đủ trên com-DBLP ước tính mất trên 30 giờ với Closeness và trên 120 giờ với Betweenness. Lấy mẫu 200 đỉnh chỉ mất chưa tới 10 phút, đổi lại kết quả chỉ gần đúng: hai lần lấy mẫu Betweenness trên com-DBLP mới trùng 52% ở top 50.

## 3. Điểm mạnh

- Kết quả giải thích được: có thể chỉ ra vì sao một người đứng đầu hoặc vì sao hai người được gợi ý (bạn chung là ai). Mô hình học máy khó làm được điều này.
- Không cần dữ liệu cá nhân hay lịch sử hoạt động, chỉ cần danh sách quan hệ; không cần huấn luyện.
- Ý tưởng vẫn được dùng trong thực tế: X dùng PageRank và tìm cộng đồng, Facebook dùng bạn của bạn và bạn chung.

## 4. Lưu ý khi đọc kết quả

- ego-Twitter và ego-Facebook được ghép từ các mạng quanh một số người, không phải mẫu ngẫu nhiên của cả mạng xã hội, nên không suy ra được cho toàn bộ X hay Facebook.
- com-DBLP là mạng đồng tác giả. "Cộng đồng thật" ở đây là nơi đăng bài, không chắc trùng với các nhóm cộng tác.
- X chỉ công bố một phần mã nguồn; Facebook chỉ mô tả một số tín hiệu chính, không công bố thuật toán.

## Nguồn (xem ngày 28/12/2026)

1. X, SimClusters: https://github.com/twitter/the-algorithm/blob/main/src/scala/com/twitter/simclusters_v2/README.md (mã công bố năm 2023)
2. X, mã nguồn trang For You: https://github.com/xai-org/x-algorithm (năm 2026)
3. X, TweepCred: https://github.com/twitter/the-algorithm/tree/main/src/scala/com/twitter/graph/batch/job/tweepcred
4. Meta, People You May Know: https://transparency.meta.com/features/explaining-ranking/fb-people-you-may-know/
5. Snap, GiGL: https://arxiv.org/abs/2502.15054
6. Geisberger, Sanders, Schultes, *Better Approximation of Betweenness Centrality*, ALENEX 2008 (cách ước lượng Betweenness)
