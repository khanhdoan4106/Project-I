# Thời gian chạy trên dữ liệu Facebook (SNAP)

Đồ thị con gồm k người đầu tiên (tên 0..k−1) của `data/facebook_combined.txt` và các cạnh giữa họ. Thời gian tính bằng mili giây, đo một lần, phụ thuộc máy nên chỉ dùng để so xu hướng. Betweenness là O(n·m) nên chỉ đo tới 1000 người.

Máy đo: Python 3.14.7, Windows 11. Tạo lại bằng `python scripts/benchmark.py`.

| n | m | BFS | Thành phần liên thông | PageRank | Louvain | Modularity | Số cộng đồng | Betweenness |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 250 | 1418 | 0.4 | 0.3 | 8.7 | 10.2 | 0.454 | 8 | 157 |
| 500 | 4337 | 0.8 | 0.7 | 19.6 | 26.1 | 0.596 | 7 | 1212 |
| 1000 | 9890 | 1.5 | 1.8 | 37.3 | 37.6 | 0.711 | 16 | 2771 |
| 2000 | 37645 | 6.9 | 6.4 | 115.2 | 218.6 | 0.689 | 11 | – |
| 4039 | 88234 | 19.9 | 17.9 | 224.4 | 440.1 | 0.835 | 16 | – |
