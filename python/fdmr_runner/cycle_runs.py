"""Each cycle mode's last run, kept beside the published cycles (#55).

    python -m fdmr_runner.cycle_runs FILE MODE STARTED STATUS

FILE is a small JSON file, {mode: {"started", "finished", "status"}}, one
entry per run, each replaced by its latest. A region's own cycle (its
region.toml's [schedule], fdmr_runner.schedule) is keyed `kind:region`, such as
`hourly:rhine-meuse`; a run of every region together by its kind alone
(hourly, full, nightly; `delta` is read as `full`, its name before #180).
STATUS is the cycle's exit status (0: every step worked; anything else: a
step failed), or `unit-failed` when systemd ended the cycle itself (its
OnFailure unit: a timeout or a crash), for check.html to show. Written whole
and renamed into place, so a reader never sees half of it.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path


def record(path: Path, mode: str, started: int, status: str, now: int | None = None) -> dict:
    """Set `mode`'s last run in the file at `path`; returns the whole record.
    A `delta` cycle's run (the `full` cycle's name before #180) is recorded
    as `full`'s, and `delta`'s old entry goes."""
    runs = {}
    if path.exists():
        try:
            runs = json.loads(path.read_text(encoding="utf-8"))
        except ValueError:
            runs = {}
    kind, colon, where = mode.partition(":")
    if kind in ("delta", "full"):
        mode = "full" + colon + where
        runs.pop("delta" + colon + where, None)
    t = int(time.time() if now is None else now)
    if status == "unit-failed" and runs.get(mode, {}).get("finished", 0) >= t - 120:
        return runs  # cycle.sh itself has just recorded how it ended: a failed step, not systemd
    ok = status == "0"
    runs[mode] = {"started": int(started) or None, "finished": t,
                  "status": "ok" if ok else ("ended by systemd (timeout or crash)" if status == "unit-failed" else "a step failed")}
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(runs, separators=(",", ":")), encoding="utf-8")
    os.replace(tmp, path)
    return runs


def main(argv: list[str] | None = None) -> int:
    a = sys.argv[1:] if argv is None else argv
    if len(a) != 4:
        print(__doc__)
        return 2
    record(Path(a[0]), a[1], int(a[2]) if a[2].isdigit() else 0, a[3])
    return 0


if __name__ == "__main__":
    sys.exit(main())
