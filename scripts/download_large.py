"""Tải hai mạng lớn của SNAP (ego-Twitter, com-DBLP) về data/raw/ để chạy large_networks.py.

Tệp nén khoảng 15 MB, giải nén khoảng 65 MB, không đẩy lên repo. Đã có tệp thì không tải lại.

Cách chạy (từ thư mục gốc của repo):
    python scripts/download_large.py
"""

import gzip
import shutil
import sys
import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
SNAP = "https://snap.stanford.edu/data/"
FILES = [
    "twitter_combined.txt.gz",                      # moi dong "a b": a theo doi b
    "bigdata/communities/com-dblp.ungraph.txt.gz",
    "bigdata/communities/com-dblp.all.cmty.txt.gz",     # moi dong la mot cong dong that
]


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # pyright: ignore[reportAttributeAccessIssue]
    RAW.mkdir(parents=True, exist_ok=True)
    for path in FILES:
        out = RAW / path.split("/")[-1].removesuffix(".gz")
        if out.exists():
            print("Đã có", out.name)
            continue
        print("Đang tải", SNAP + path)
        tmp = out.with_suffix(".part")
        with urllib.request.urlopen(SNAP + path, timeout=60) as resp, gzip.open(resp) as src, open(tmp, "wb") as dst:
            shutil.copyfileobj(src, dst)
        tmp.replace(out)                            # xong moi doi ten, tranh de lai tep hong


if __name__ == "__main__":
    main()
