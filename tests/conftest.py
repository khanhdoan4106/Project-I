import sys
from pathlib import Path

# Thêm src (gói sna) và thư mục gốc (gói web của giao diện) vào sys.path khi chạy pytest
ROOT = Path(__file__).resolve().parent.parent
for p in (ROOT / "src", ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
