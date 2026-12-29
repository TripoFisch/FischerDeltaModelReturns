"""Two seasons outside the earlier clock test. Preserve empty site responses."""

from collect_meters import SITES, get
from datetime import date, timedelta
from pathlib import Path
import json


def main():
    for year in (2016, 2020):
        p = Path(f"discharge-archive-{year}.json")
        rows = json.loads(p.read_text()) if p.exists() else {}
        for site, name in SITES.items():
            a = rows.setdefault(site, dict(name=name, sources=[]))["sources"]
            for j, m in enumerate((6, 12)):
                if j < len(a):
                    continue
                assert j == len(a)
                u = date(year, m, 1)
                a.append(get(site, u - timedelta(days=30), u + timedelta(days=15)))
                p.write_text(json.dumps(rows, indent=2) + "\n")
        print(year, len(rows), sum(len(f["sources"]) for f in rows.values()))


if __name__ == "__main__":
    main()
