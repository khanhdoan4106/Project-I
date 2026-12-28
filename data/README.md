# Dữ liệu

Cả hai bộ dữ liệu đều có sẵn trong repo. Mỗi file cạnh có dạng `u v` trên một dòng (số nguyên, đồ thị vô hướng, mỗi cạnh ghi một lần).

| Bộ dữ liệu | File | Số nút | Số cạnh |
|---|---|---|---|
| Facebook (SNAP) | `facebook_combined.txt` | 4.039 | 88.234 |
| Karate Club | `karate.txt`, `karate_labels.txt` | 34 | 78 |

## Facebook (SNAP)

Nguồn: https://snap.stanford.edu/data/ego-Facebook.html

Mạng bạn bè trên Facebook đã được ẩn danh, mỗi nút là một người, mỗi cạnh là một quan hệ bạn bè. File nặng khoảng 850 KB, nút đánh số từ 0 đến 4038.

Tải lại từ SNAP (chạy từ thư mục gốc của repo):

```powershell
python scripts/download_data.py
```

Script tải file nén về `data/raw/` (đã có thì không tải lại, thêm `--force` để tải lại), giải nén ra `data/facebook_combined.txt` rồi kiểm tra lại số nút và số cạnh. File nén không được đẩy lên repo.

## Mạng lớn (không có trong repo)

Dùng cho `scripts/large_networks.py` và `scripts/compare_methods.py`, tải về `data/raw/` bằng `python scripts/download_large.py` (khoảng 15 MB):

- ego-Twitter (81.306 người, coi là vô hướng thì có 1.342.296 quan hệ): https://snap.stanford.edu/data/ego-Twitter.html
- com-DBLP (317.080 người, 1.049.866 quan hệ, có nhãn cộng đồng): https://snap.stanford.edu/data/com-DBLP.html

## Số liệu so sánh

`so-sanh.json` do `scripts/compare_methods.py` ghi ra, trang So sánh trên web đọc tệp này để không phải chạy lại trên mạng lớn.

## Karate Club

Nguồn: mạng câu lạc bộ karate của Zachary (1977), lấy từ `networkx.karate_club_graph()`.

- `karate.txt`: danh sách cạnh, nút đánh số từ 0 đến 33. Chỉ giữ cạnh, không giữ trọng số.
- `karate_labels.txt`: nhóm thật của mỗi người, mỗi dòng dạng `u club`, `club` là `Mr. Hi` hoặc `Officer`. Nhãn `Mr. Hi` có dấu cách nên khi đọc chỉ tách ở dấu cách đầu tiên. File này dùng để so với kết quả Louvain.

Tạo lại hai file (cần cài `requirements.txt`):

```powershell
python scripts/export_karate.py
```
