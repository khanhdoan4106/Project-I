# Phân tích mạng xã hội và phát hiện cộng đồng

Đây là repo Project 1 của mình. Đề tài là tự cài đặt các thuật toán trên đồ thị để phân tích một mạng xã hội: tìm các nhóm người liên thông, đường đi ngắn nhất giữa hai người, đo xem ai là người quan trọng trong mạng (Degree, Closeness, Betweenness, PageRank), chia mạng thành các cộng đồng bằng thuật toán Louvain (có so với lan truyền nhãn), mô phỏng lan truyền thông tin, dự đoán cặp người sẽ kết bạn và kiểm tra độ bền của mạng khi mất dần người. Thư viện NetworkX chỉ dùng để đối chiếu xem kết quả mình tự cài có đúng không.

Dữ liệu thử nghiệm gồm mạng Karate Club và bộ dữ liệu Facebook ego network của SNAP, cả hai đều có sẵn trong thư mục `data/` (xem [data/README.md](data/README.md)).

## Cấu trúc thư mục

```
src/sna/     mã nguồn các thuật toán
app.py       giao diện web (Streamlit)
web/         phần vẽ hình, giải thích số liệu và nhận xét so sánh cho giao diện web
tests/       các file test chạy bằng pytest
scripts/     script phụ trợ (tải dữ liệu, đo thời gian, so sánh độ đo, thực nghiệm mở rộng, thử trên mạng lớn, so sánh thuật toán, so với thuật toán của mạng xã hội lớn)
docs/        kết quả thực nghiệm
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

## Giao diện web

Sau khi cài thư viện, chạy trong thư mục repo:

```powershell
streamlit run app.py
```

Trình duyệt sẽ mở trang web gồm 7 phần: xem mạng lưới, tìm đường nối hai người, các cộng đồng do Louvain tìm ra, xếp hạng và so sánh các độ đo, hồ sơ một người (thứ hạng, bạn bè, gợi ý kết bạn), mô phỏng (lan truyền tin, gợi ý kết bạn, độ bền của mạng), so sánh các thuật toán (mỗi cách mạnh, yếu ở đâu và hợp khi nào, so với cách X, Pinterest, Facebook công bố). Có thể chọn mạng Karate Club, mạng Facebook (chọn số người muốn xem) hoặc tải lên tệp danh sách cạnh của mình (mỗi dòng là hai người, cách nhau bằng dấu cách, dấu phẩy hoặc dấu chấm phẩy).
