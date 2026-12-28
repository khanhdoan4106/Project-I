# Lan truyền thông tin, dự đoán kết bạn, độ bền của mạng

Tạo bằng `python scripts/extensions.py`. Nhận xét nằm trong [bao-cao-thuc-nghiem.md](bao-cao-thuc-nghiem.md).

- **Lan truyền**: mô hình Independent Cascade, người vừa biết tin kể cho từng bạn đúng một lần, thành công với xác suất p.
- **Dự đoán kết bạn**: giấu bớt cạnh rồi xem các cặp bị giấu có được chấm điểm cao không. AUC là xác suất một cặp bị giấu có điểm cao hơn một cặp không quen nhau.
- **Độ bền**: xoá dần người theo thứ hạng tính một lần trên mạng ban đầu. R là trung bình tỉ lệ thành phần lớn nhất qua mọi lần xoá, càng cao càng bền.

## Karate Club

### Lan truyền thông tin

Số người biết tin trung bình sau 1000 lần mô phỏng, bắt đầu từ 3 người:

| Cách chọn người khởi đầu | p = 0,05 | p = 0,10 | p = 0,20 |
|---|---|---|---|
| Degree | 5,3 | 8,1 | 14,4 |
| Closeness | 5,3 | 8,0 | 14,2 |
| Betweenness | 5,3 | 8,1 | 14,4 |
| PageRank | 5,3 | 8,1 | 14,4 |
| Ngẫu nhiên | 3,9 | 5,4 | 11,1 |

### Dự đoán kết bạn

Giấu 10% số cạnh (8 cạnh), trung bình 5 lần giấu khác nhau:

| Cách chấm điểm | AUC | Đoán trúng trong 8 cặp điểm cao nhất |
|---|---|---|
| Số bạn chung | 0,708 | 15,0% |
| Jaccard | 0,623 | 0,0% |
| Adamic–Adar | 0,730 | 15,0% |
| Đoán bừa | 0,500 | 1,6% |

### Độ bền

Thành phần liên thông lớn nhất còn bao nhiêu phần trăm số người ban đầu:

| Thứ tự xoá | Xoá 1% | Xoá 5% | Xoá 10% | Xoá 20% | Xoá 50% | Chỉ số R |
|---|---|---|---|---|---|---|
| Degree | 100,0% | 76,5% | 58,8% | 17,6% | 5,9% | 0,144 |
| Closeness | 100,0% | 76,5% | 70,6% | 23,5% | 11,8% | 0,194 |
| Betweenness | 100,0% | 76,5% | 58,8% | 17,6% | 5,9% | 0,145 |
| PageRank | 100,0% | 76,5% | 58,8% | 17,6% | 5,9% | 0,138 |
| Ngẫu nhiên | 100,0% | 93,4% | 89,4% | 74,7% | 39,0% | 0,412 |

## Facebook (SNAP)

### Lan truyền thông tin

Số người biết tin trung bình sau 1000 lần mô phỏng, bắt đầu từ 10 người:

| Cách chọn người khởi đầu | p = 0,01 | p = 0,02 | p = 0,05 |
|---|---|---|---|
| Degree | 303,9 | 901,8 | 2158,9 |
| Closeness | 111,7 | 685,5 | 1987,7 |
| Betweenness | 247,1 | 923,5 | 2198,6 |
| PageRank | 246,9 | 931,8 | 2231,6 |
| Ngẫu nhiên | 96,1 | 602,1 | 2039,0 |

### Dự đoán kết bạn

Giấu 10% số cạnh (8823 cạnh), trung bình 5 lần giấu khác nhau:

| Cách chấm điểm | AUC | Đoán trúng trong 1000 cặp điểm cao nhất |
|---|---|---|
| Số bạn chung | 0,992 | 74,6% |
| Jaccard | 0,990 | 44,6% |
| Adamic–Adar | 0,993 | 75,6% |
| Đoán bừa | 0,500 | 0,1% |

### Độ bền

Thành phần liên thông lớn nhất còn bao nhiêu phần trăm số người ban đầu:

| Thứ tự xoá | Xoá 1% | Xoá 5% | Xoá 10% | Xoá 20% | Xoá 50% | Chỉ số R |
|---|---|---|---|---|---|---|
| Degree | 97,2% | 92,8% | 87,8% | 65,8% | 22,7% | 0,295 |
| Closeness | 76,9% | 33,5% | 33,5% | 33,5% | 18,2% | 0,202 |
| Betweenness | 58,9% | 30,1% | 26,6% | 17,8% | 8,1% | 0,104 |
| PageRank | 90,0% | 86,0% | 69,3% | 43,8% | 19,4% | 0,255 |
| Ngẫu nhiên | 99,0% | 94,5% | 89,3% | 78,3% | 43,7% | 0,452 |
