"""Unscored periods for testing the Atchafalaya fork. Save agency responses verbatim."""

import sys
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

import fetch

EARLY = [date(2024, m, 5) for m in (2, 3, 5, 6, 8, 9, 11, 12)]
LATE = [
    date(y, m, 13) - timedelta(days=22)
    for y in (2025, 2026)
    for m in (4, 5, 6, 7)
]


def urls():
    with patch.object(fetch, "BLOCKS", EARLY + LATE):
        yield from fetch.urls()


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(exist_ok=True, parents=True)
    for key, url in urls():
        fetch.download(folder, key, url)
    missing = [key for key, _ in urls() if not (folder / (key + ".json")).is_file()]
    if missing:
        raise SystemExit(f"Missing responses {missing}")
