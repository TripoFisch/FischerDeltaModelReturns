"""Import the Delta Stewardship Council food-web synthesis group's monthly
Bay Study averages (#183; ref:swg21_foodwebs): catch per tow by region,
month, gear and age group, since 1980.

The repository states no licence: these are for internal checks, and nothing
made from them is published without the working group's leave
(fish.SOURCES). A missing value ("NA": the gear did not fish the region that
month) is left out, never read as zero.

usage:  python -I swg21.py [--data DIR] [--out DIR]
writes  <out>/swg21_monthly.csv.gz (the tidy table; date is the month, place the region,
        measure "catch_per_tow_midwater" or "catch_per_tow_otter")
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fish  # noqa: E402

SOURCE = "swg21-foodwebs-baystudy"
FILE = Path("swg21-foodwebs-baystudy") / "fish_BayStudy_monthly.csv"
NAMES = {"AmericanShad": "american_shad", "StripedBass": "striped_bass"}
STAGE = {"": "all ages", "age0": "age-0", "age1above": "age-1+"}
COLUMN = re.compile(r"^BayStudy_(MidwaterTrawl|OtterTrawl)_fish_catch_per_tow_([A-Za-z]+?)(?:_(age0|age1above))?$")


def rows(path: Path) -> list[dict]:
    regions = fish.areas_config()["swg21_regions"]
    out = []
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            reg = regions.get(r["Region"], {})
            for col, v in r.items():
                m = COLUMN.match(col or "")
                if not m or m.group(2) not in NAMES or v in ("", "NA", None):
                    continue
                gear = "midwater" if m.group(1) == "MidwaterTrawl" else "otter"
                out.append({"date": f"{int(r['Year']):04d}-{int(r['Month']):02d}", "place": r["Region"],
                            "area": reg.get("area", ""), "reach": "|".join(reg.get("reaches", [])),
                            "species": NAMES[m.group(2)], "life_stage": STAGE[m.group(3) or ""],
                            "measure": f"catch_per_tow_{gear}", "value": float(v), "units": "fish per tow", "source": SOURCE})
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    rs = rows(fish.data_dir(a.data) / FILE)
    p = fish.out_dir(a.out) / "swg21_monthly.csv.gz"
    n = fish.write_csv(p, rs, fish.COLUMNS)
    months = sorted({r["date"] for r in rs})
    print(f"wrote {p}: {n} rows, {months[0]} to {months[-1]}" if rs else f"wrote {p}: no rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
