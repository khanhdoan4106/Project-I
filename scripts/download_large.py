"""Tải các mạng lớn của SNAP về data/raw/ để chạy large_networks.py, compare_methods.py và compare_apps.py.

Gồm ego-Twitter, com-DBLP, com-Youtube, Higgs Twitter: tải khoảng 85 MB, chiếm khoảng 160 MB, không đẩy lên repo. Đã có tệp thì không tải lại.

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
    "bigdata/communities/com-youtube.ungraph.txt.gz",
    "bigdata/communities/com-youtube.all.cmty.txt.gz",
]
PACKED = [                                          # tep lon, de nguyen dang nen
    "higgs-social_network.edgelist.gz",             # moi dong "a b": a theo doi b
    "higgs-activity_time.txt.gz",                   # "a b thoi-gian loai": a dang lai (RT), tra loi (RE), nhac ten (MT) b
]


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # pyright: ignore[reportAttributeAccessIssue]
    RAW.mkdir(parents=True, exist_ok=True)
    for path in FILES + PACKED:
        name = path.split("/")[-1]
        out = RAW / (name if path in PACKED else name.removesuffix(".gz"))
        if out.exists():
            print("Đã có", out.name)
            continue
        print("Đang tải", SNAP + path)
        tmp = out.with_suffix(".part")
        with urllib.request.urlopen(SNAP + path, timeout=60) as resp, open(tmp, "wb") as dst:
            shutil.copyfileobj(resp if path in PACKED else gzip.open(resp), dst)
        tmp.replace(out)                            # xong moi doi ten, tranh de lai tep hong


if __name__ == "__main__":
    main()
