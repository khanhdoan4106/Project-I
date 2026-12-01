# Phân tích mạng xã hội và phát hiện cộng đồng

Đây là repo Project 1 của mình. Đề tài là tự cài đặt các thuật toán trên đồ thị để phân tích một mạng xã hội: tìm các nhóm người liên thông, đường đi ngắn nhất giữa hai người, đo xem ai là người quan trọng trong mạng (Degree, Closeness, Betweenness, PageRank) và chia mạng thành các cộng đồng bằng thuật toán Louvain. Thư viện NetworkX chỉ dùng để đối chiếu xem kết quả mình tự cài có đúng không.

Dữ liệu thử nghiệm gồm mạng Karate Club (có sẵn trong NetworkX) và bộ dữ liệu Facebook ego network của SNAP (xem [data/README.md](data/README.md)).

## Cấu trúc thư mục

```
src/sna/     mã nguồn các thuật toán
tests/       các file test chạy bằng pytest
scripts/     script phụ trợ (tải dữ liệu SNAP)
data/        dữ liệu (dữ liệu thô để trong data/raw/, không đẩy lên repo)
```

## Cài đặt và chạy test (Windows)

Cần cài Python 3.11 trở lên. Mở PowerShell trong thư mục repo rồi chạy lần lượt:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest
```

Nếu PowerShell báo không cho chạy script khi kích hoạt venv thì chạy lệnh này một lần rồi kích hoạt lại:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Mỗi lần push hoặc mở PR, GitHub Actions sẽ tự chạy pytest trên Python 3.11.
