"""Two disjoint sets of six requests per public gauge. Leave 2025 untouched."""

from datetime import date, timedelta
import json, sys
from pathlib import Path
from collect_meters import SITES, get


def acquire(y, part):
    assert y in (2023, 2022) and part in (0, 1)
    p = Path(f"discharge-archive-{y}.json")
    rows = json.loads(p.read_text()) if p.exists() else {}
    start = date(y, 1, 1)
    for code, name in SITES.items():
        a = rows.setdefault(code, dict(name=name, sources=[]))["sources"]
        for j in range(3 * part, 3 * (part + 1)):
            if len(a) > j:
                continue
            assert len(a) == j
            x = start + timedelta(days=j * 45)
            end = min(x + timedelta(days=45), date(y, 9, 16))
            obj = get(code, x, end)
            a.append(obj)
            p.write_text(json.dumps(rows, indent=2) + "\n")
    print(len(rows), sum(len(i["sources"]) for i in rows.values()))


if __name__ == "__main__":
    acquire(int(sys.argv[1]), int(sys.argv[2]))
