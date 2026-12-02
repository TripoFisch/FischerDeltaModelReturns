"""The solver shadow's record for the validation report (#132): each live
cycle's shadow.json (fdmr_runner.shadow; docs/format.md), our own solver
beside DSM2's HYDRO over the run's last days, kept cycle by cycle in
tools/validation/solver/shadow.json, which tools/validation_doc.py reads.

SOURCE is a published shadow.json: a path (on the runner, the region's
published current/shadow.json) or its URL on the published site. A cycle
already recorded (by its run) is replaced, not repeated; a shadow that did not
run (`ok` false) is recorded with its error.

usage:
  python tools/validation/solver/shadow_record.py SOURCE [--json tools/validation/solver/shadow.json]
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEEP = ("reach", "run", "days", "ok", "error", "version", "window", "network", "overall", "checks", "peak_mb")


def read(source: str) -> dict:
    if source.startswith(("http://", "https://")):
        req = urllib.request.Request(source, headers={"User-Agent": "fdmr-validation"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode("utf-8"))
    return json.loads(Path(source).read_text(encoding="utf-8"))


def record(held: dict, shadow: dict) -> dict:
    """The record with this cycle's shadow added (or replacing the same run's), in run order."""
    entry = {k: shadow[k] for k in KEEP if k in shadow}
    if "seconds" in shadow:
        entry["seconds_total"] = shadow["seconds"].get("total")
    cycles = [c for c in held.get("cycles", []) if c.get("run") != entry.get("run")] + [entry]
    return {"made_by": "tools/validation/solver/shadow_record.py", "cycles": sorted(cycles, key=lambda c: c.get("run") or "")}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source")
    ap.add_argument("--json", type=Path, default=HERE / "shadow.json")
    a = ap.parse_args(argv)
    held = json.loads(a.json.read_text(encoding="utf-8")) if a.json.exists() else {}
    out = record(held, read(a.source))
    a.json.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {a.json}: {len(out['cycles'])} cycles")
    return 0


if __name__ == "__main__":
    sys.exit(main())
