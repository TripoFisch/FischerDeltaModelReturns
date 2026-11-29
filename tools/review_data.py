"""Write ui/public/validation.json, the review page's catalogue of checks
(#131): per region, every check of tools/validation/checks.toml (what it
tests, its data, what was held out, its period and how it runs), the dye
clouds' results (tools/validation/rhine_dye/results.json) where the region has
that check, and the station checks of the region's committed snapshot
(tools/validation/snapshots/<region>.json). The forecasts, skill and
experiments the page shows are the runner's own published files, read live.

    python tools/review_data.py           write it
    python tools/review_data.py --check   fail if it is out of date

Standard library only.
"""

from __future__ import annotations

import argparse
import json
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "ui" / "public" / "validation.json"


def build(root: Path = ROOT) -> dict:
    checks = tomllib.loads((root / "tools" / "validation" / "checks.toml").read_text(encoding="utf-8"))["check"]
    regions: dict[str, dict] = {}
    for c in checks:
        r = regions.setdefault(c["region"], {"checks": []})
        row = {k: c[k] for k in ("id", "kind", "quantity", "data", "held_out", "period", "run", "results", "render") if k in c}
        r["checks"].append(row)
        if c.get("render") == "dye":
            r["dye"] = json.loads((root / c["results"]).read_text(encoding="utf-8"))
    for rid, r in regions.items():
        snap = root / "tools" / "validation" / "snapshots" / f"{rid}.json"
        if snap.exists():
            s = json.loads(snap.read_text(encoding="utf-8"))
            r["snapshot"] = {"taken": s.get("taken"), "cycle": s.get("cycle"), "station_checks": s.get("station_checks")}
    return {"generated_by": "tools/review_data.py", "regions": regions}


def text(doc: dict) -> str:
    return json.dumps(doc, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    want = text(build())
    if args.check:
        have = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if have != want:
            print(f"{OUT.relative_to(ROOT).as_posix()} is out of date: run python tools/review_data.py")
            return 1
        print("validation.json ok")
        return 0
    OUT.write_text(want, encoding="utf-8", newline="\n")
    print(f"wrote {OUT.relative_to(ROOT).as_posix()}: {len(want) // 1000} kB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
