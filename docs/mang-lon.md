# Thử trên mạng lớn

Thời gian đo một lần nên chỉ để so xu hướng. TPLT là thành phần liên thông. Máy đo: Python 3.14.7, Windows 11. Tạo lại bằng `python scripts/download_large.py` rồi `python scripts/large_networks.py`.

ego-Twitter được coi là vô hướng (có theo dõi ít nhất một chiều thì là quen nhau). com-DBLP là mạng đồng tác giả, không phải mạng xã hội, dùng vì có nhãn cộng đồng.

## 1. Sai số khi lấy mẫu

Mạng Facebook, so với kết quả chính xác, trung bình 5 lần lấy mẫu. ρ là tương quan hạng Spearman, top 50 là tỉ lệ trùng 50 người đứng đầu.

| Số đỉnh mẫu | Closeness ρ | top 50 | Betweenness ρ | top 50 |
|---|---:|---:|---:|---:|
| 50 | 0,906 | 70% | 0,722 | 91% |
| 100 | 0,947 | 73% | 0,804 | 94% |
| 200 | 0,983 | 80% | 0,882 | 95% |
| 500 | 0,995 | 94% | 0,957 | 96% |

## 2. Chạy trên mạng lớn

| Mạng | Số người | Số quan hệ | Bậc TB | Bộ nhớ đồ thị | Số TPLT | Số cộng đồng | Cộng đồng lớn nhất | Modularity |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ego-Twitter | 81.306 | 1.342.296 | 33,0 | 172 MB | 1 | 84 | 14.782 | 0,789 |
| com-DBLP | 317.080 | 1.049.866 | 6,6 | 201 MB | 1 | 530 | 27.940 | 0,809 |

Thời gian (giây), chạy lần lượt từng thuật toán. Cột Closeness và Betweenness ứng với 200 đỉnh mẫu, hai cột cuối là khi chạy từ mọi đỉnh; cả bốn cột được suy ra từ thời gian chạy 10 đỉnh.

| Mạng | Đọc tệp | TPLT | PageRank | Louvain | Closeness | Betweenness | Closeness đầy đủ | Betweenness đầy đủ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ego-Twitter | 3,3 | 0,2 | 11,9 | 5,9 | 41 | 117 | 5 giờ | 13 giờ |
| com-DBLP | 2,1 | 0,3 | 23,2 | 15,0 | 73 | 286 | 32 giờ | 126 giờ |

Không có kết quả chính xác để so, nên so hai lần lấy mẫu độc lập (200 đỉnh mỗi lần): càng giống nhau thì ước lượng càng ổn định.

| Mạng | Closeness ρ | top 50 | Betweenness ρ | top 50 |
|---|---:|---:|---:|---:|
| ego-Twitter | 0,995 | 82% | 0,982 | 84% |
| com-DBLP | 0,997 | 84% | 0,996 | 52% |

## 3. Người nhiều bạn nhất

Hạng của người nhiều bạn nhất ở ba độ đo kia, và tỉ lệ trùng top 50 của Degree với từng độ đo.

| Mạng | Số bạn | Hạng Clo. | Hạng Bet. | Hạng PR | Trùng Clo. | Trùng Bet. | Trùng PR |
|---|---:|---:|---:|---:|---:|---:|---:|
| ego-Twitter | 3.383 | 2 | 2 | 1 | 42% | 66% | 84% |
| com-DBLP | 343 | 6 | 6 | 11 | 40% | 42% | 70% |

## 4. Hạn chế đo được

### Mỗi người chỉ thuộc một cộng đồng

- com-DBLP có 13.477 cộng đồng thật, cỡ trung vị 8 người. Trong 260.998 người có nhãn, 110.806 người (42,5%) thuộc từ hai cộng đồng trở lên.
- Louvain chỉ tìm ra 530 nhóm. Độ khớp nhóm thật (F1 trung bình hai chiều) là 0,171; xáo trộn nhãn ngẫu nhiên thì được 0,047.

### Bỏ qua hướng theo dõi

- Trên ego-Twitter, 68,3% số quan hệ chỉ có một chiều.
- PageRank vô hướng so với có hướng: ρ = 0,780, trùng top 50 là 68%.

### Chỉ gợi ý được người có bạn chung

Giấu 10% số quan hệ. Bảng ghi tỉ lệ bạn bị giấu còn ít nhất một bạn chung, tức là tỉ lệ tối đa mà số bạn chung, Jaccard và Adamic–Adar có thể tìm lại, chia theo số bạn còn lại của người được gợi ý (trong ngoặc là số trường hợp).

| Mạng | 0–5 bạn | 6–20 bạn | 21–100 bạn | trên 100 bạn |
|---|---:|---:|---:|---:|
| Facebook | 86,8% (234) | 99,2% (1.932) | 99,9% (8.856) | 99,8% (6.624) |
| ego-Twitter | 88,1% (8.917) | 99,2% (36.161) | 99,7% (125.595) | 99,2% (97.787) |
| com-DBLP | 83,6% (74.788) | 92,1% (76.625) | 92,3% (53.745) | 96,3% (4.816) |
