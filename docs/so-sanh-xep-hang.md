# So sánh xếp hạng giữa các độ đo

Tạo bằng `python scripts/compare_rankings.py`. Spearman = 1 là hai độ đo xếp hạng giống hệt nhau, 0 là không liên quan. Tỉ lệ top k = số người chung trong top k của hai độ đo chia cho k.

## Karate Club

34 người, 78 cạnh.

Tương quan hạng Spearman:

| | Degree | Closeness | Betweenness | PageRank |
|---|---|---|---|---|
| Degree | 1.000 | 0.895 | 0.905 | 0.979 |
| Closeness | 0.895 | 1.000 | 0.898 | 0.825 |
| Betweenness | 0.905 | 0.898 | 1.000 | 0.879 |
| PageRank | 0.979 | 0.825 | 0.879 | 1.000 |

Tỉ lệ người chung trong top 5:

| | Degree | Closeness | Betweenness | PageRank |
|---|---|---|---|---|
| Degree | 1.00 | 0.60 | 0.80 | 1.00 |
| Closeness | 0.60 | 1.00 | 0.80 | 0.60 |
| Betweenness | 0.80 | 0.80 | 1.00 | 0.80 |
| PageRank | 1.00 | 0.60 | 0.80 | 1.00 |

Top 5 của từng độ đo:

| Hạng | Degree | Closeness | Betweenness | PageRank |
|---|---|---|---|---|
| 1 | 33 | 0 | 0 | 33 |
| 2 | 0 | 2 | 33 | 0 |
| 3 | 32 | 33 | 32 | 32 |
| 4 | 2 | 31 | 2 | 2 |
| 5 | 1 | 8 | 31 | 1 |

Người nhiều bạn nhất đứng thứ mấy ở từng độ đo:

| Người | Degree | Closeness | Betweenness | PageRank |
|---|---|---|---|---|
| 33 (17 bạn) | 1 | 3 | 2 | 1 |

Thời gian tính (giây): Degree 0.0, Closeness 0.0, Betweenness 0.0, PageRank 0.0.

## Facebook (SNAP)

4039 người, 88234 cạnh.

Tương quan hạng Spearman:

| | Degree | Closeness | Betweenness | PageRank |
|---|---|---|---|---|
| Degree | 1.000 | 0.430 | 0.788 | 0.838 |
| Closeness | 0.430 | 1.000 | 0.479 | 0.234 |
| Betweenness | 0.788 | 0.479 | 1.000 | 0.758 |
| PageRank | 0.838 | 0.234 | 0.758 | 1.000 |

Tỉ lệ người chung trong top 10:

| | Degree | Closeness | Betweenness | PageRank |
|---|---|---|---|---|
| Degree | 1.00 | 0.20 | 0.50 | 0.50 |
| Closeness | 0.20 | 1.00 | 0.40 | 0.40 |
| Betweenness | 0.50 | 0.40 | 1.00 | 0.60 |
| PageRank | 0.50 | 0.40 | 0.60 | 1.00 |

Tỉ lệ người chung trong top 50:

| | Degree | Closeness | Betweenness | PageRank |
|---|---|---|---|---|
| Degree | 1.00 | 0.16 | 0.18 | 0.30 |
| Closeness | 0.16 | 1.00 | 0.54 | 0.26 |
| Betweenness | 0.18 | 0.54 | 1.00 | 0.38 |
| PageRank | 0.30 | 0.26 | 0.38 | 1.00 |

Top 10 của từng độ đo:

| Hạng | Degree | Closeness | Betweenness | PageRank |
|---|---|---|---|---|
| 1 | 107 | 107 | 107 | 3437 |
| 2 | 1684 | 58 | 1684 | 107 |
| 3 | 1912 | 428 | 3437 | 1684 |
| 4 | 3437 | 563 | 1912 | 0 |
| 5 | 0 | 1684 | 1085 | 1912 |
| 6 | 2543 | 171 | 0 | 348 |
| 7 | 2347 | 348 | 698 | 686 |
| 8 | 1888 | 483 | 567 | 3980 |
| 9 | 1800 | 414 | 58 | 414 |
| 10 | 1663 | 376 | 428 | 698 |

Người nhiều bạn nhất đứng thứ mấy ở từng độ đo:

| Người | Degree | Closeness | Betweenness | PageRank |
|---|---|---|---|---|
| 107 (1045 bạn) | 1 | 1 | 1 | 2 |

Thời gian tính (giây): Degree 0.0, Closeness 107.6, Betweenness 212.6, PageRank 0.3.
