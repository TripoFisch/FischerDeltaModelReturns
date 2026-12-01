"""Each region's own cycle times, and the systemd timers that run them.

    python -m fdmr_runner.schedule check REGIONS_DIR
    python -m fdmr_runner.schedule table REGIONS_DIR
    python -m fdmr_runner.schedule units REGIONS_DIR OUT_DIR
    python -m fdmr_runner.schedule regions REGIONS_DIR

A region's `[schedule]` in its region.toml says when each kind of cycle
(fdmr_runner.drivers.MODES: `hourly`, `full`, `nightly`; runner/schedule/cycle.sh)
runs for it alone, in UTC:

    [schedule]
    hourly = { minute = 20, skip_hours = [0, 6, 12, 18] }
    full = { minute = 20, hours = [0, 6, 12, 18] }
    nightly = { minute = 5, hours = [8] }

`minute` is the minute past the hour; `hours` the hours it runs (every hour
when left out); `skip_hours` hours it does not (where a heavier cycle does the
same work). A region without `[schedule]` has no cycles of its own. The
`full` cycle was named `delta` before 1 Dec 2026 (#180); a [schedule] naming
`delta` is refused, with its new name.

With `local = true` in [schedule], the hours are the region's own (its
`timezone`), so a nightly at `hours = [0]` runs at the region's midnight all
year, summer time or not (#180); the timer says so in its zone. The stagger is
then checked at every offset from UTC the zone takes in the coming year.

Regions are staggered (1 Dec 2026, the owner's decision): each runs at its own
times, so one region's long cycle (the Bay-Delta's DSM2, about 22 minutes)
never holds another's publish back. Two regions may not start within
MIN_GAP_MIN minutes of each other. They still share the cycle lock
(/srv/fdmr-data/.cycle.lock), so a cycle that runs long makes the next wait
its turn rather than run beside it.

`units` writes one timer per region and kind, `fdmr-cycle-<region>-<kind>.timer`,
each starting `fdmr-cycle@<kind>:<region>.service` (runner/schedule/install.sh
installs them). `regions` lists the regions with a [schedule], those
cycle.sh runs when it is given no region.
"""

from __future__ import annotations

import sys
import tomllib
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

KINDS = ("hourly", "full", "nightly")
RENAMED = {"delta": "full"}  # old kinds' names, refused with their new (#180)
MIN_GAP_MIN = 5  # minutes between two regions' cycle starts
TIMER_PREFIX = "fdmr-cycle-"


def _hours(p: str, kind: str, t: dict) -> list[int]:
    odd = set(t) - {"minute", "hours", "skip_hours"}
    if odd:
        raise ValueError(f"{p}: [schedule] {kind}: unknown settings {sorted(odd)}")
    m = t.get("minute")
    if not isinstance(m, int) or not 0 <= m <= 59:
        raise ValueError(f"{p}: [schedule] {kind}: minute must be 0 to 59")
    hours = t.get("hours", list(range(24)))
    skip = t.get("skip_hours", [])
    for h in [*hours, *skip]:
        if not isinstance(h, int) or not 0 <= h <= 23:
            raise ValueError(f"{p}: [schedule] {kind}: hours must be 0 to 23")
    out = sorted(set(hours) - set(skip))
    if not out:
        raise ValueError(f"{p}: [schedule] {kind}: runs at no hour")
    return out


def region_schedule(region_toml: str | Path) -> dict[str, dict]:
    """A region's [schedule], checked: {kind: {"minute", "hours"}} (hours as a
    sorted list, skips taken out). Empty where the region has none."""
    p = Path(region_toml)
    d = tomllib.loads(p.read_text(encoding="utf-8"))
    s = dict(d.get("schedule") or {})
    local = s.pop("local", False)
    if not isinstance(local, bool):
        raise ValueError(f"{p}: [schedule] local must be true or false")
    for old, new in RENAMED.items():
        if old in s:
            raise ValueError(f"{p}: [schedule]: the `{old}` cycle is now named `{new}` (#180)")
    odd = set(s) - set(KINDS)
    if odd:
        raise ValueError(f"{p}: [schedule]: unknown kinds of cycle {sorted(odd)}; the kinds are {list(KINDS)}")
    zone = d.get("timezone") if local else None
    if zone:
        ZoneInfo(zone)  # a zone the system knows, or this fails here rather than in systemd
    out = {k: {"minute": t["minute"] if isinstance(t, dict) else None, "hours": _hours(str(p), k, t if isinstance(t, dict) else {}),
               **({"zone": zone} if zone else {})}
           for k, t in s.items()}
    starts = [(h, v["minute"]) for v in out.values() for h in v["hours"]]
    if len(starts) != len(set(starts)):
        raise ValueError(f"{p}: [schedule]: two kinds of cycle start at the same time")
    return out


def schedules(regions_dir: str | Path) -> dict[str, dict[str, dict]]:
    """Every region's schedule, by region id (the folder's name), for the
    regions that have one."""
    out = {}
    for t in sorted(Path(regions_dir).glob("*/region.toml")):
        s = region_schedule(t)
        if s:
            out[t.parent.name] = s
    return out


def _gap(a: int, b: int) -> int:
    d = abs(a - b) % 1440
    return min(d, 1440 - d)


def offsets(zone: str | None, start: datetime | None = None) -> list[int]:
    """The offsets from UTC (minutes) a zone takes over the year from `start`
    (default now), each once; [0] for UTC."""
    if not zone:
        return [0]
    tz = ZoneInfo(zone)
    t0 = start or datetime.now(timezone.utc)
    return sorted({int((t0 + timedelta(days=d)).astimezone(tz).utcoffset().total_seconds() // 60) for d in range(0, 366)})


def clashes(all_: dict[str, dict[str, dict]], min_gap: int = MIN_GAP_MIN, start: datetime | None = None) -> list[str]:
    """Pairs of cycles of different regions that start within `min_gap`
    minutes of each other, said in words (in UTC); empty when the timetable
    is clear. A cycle in its region's own hours is checked at every offset
    its zone takes in the year from `start`."""
    starts = [(r, k, (h * 60 + v["minute"] - off) % 1440) for r, s in all_.items() for k, v in s.items()
              for off in offsets(v.get("zone"), start) for h in v["hours"]]
    out = []
    for i, (r1, k1, t1) in enumerate(starts):
        for r2, k2, t2 in starts[i + 1:]:
            if r1 != r2 and _gap(t1, t2) < min_gap:
                out.append(f"{r1} {k1} at {t1 // 60:02d}:{t1 % 60:02d} and {r2} {k2} at {t2 // 60:02d}:{t2 % 60:02d} "
                           f"UTC start {_gap(t1, t2)} min apart (at least {min_gap})")
    return out


def on_calendar(v: dict) -> str:
    """systemd's OnCalendar for one kind of cycle: in UTC, or in the region's
    own zone when its [schedule] is `local`."""
    hours = v["hours"]
    hh = "*" if hours == list(range(24)) else ",".join(f"{h:02d}" for h in hours)
    return f"*-*-* {hh}:{v['minute']:02d}:00 {v.get('zone') or 'UTC'}"


def timer(region: str, kind: str, v: dict) -> str:
    """One timer unit's text."""
    delay = "RandomizedDelaySec=60\n" if kind == "hourly" else ""
    return (f"# Generated by fdmr_runner.schedule from regions/{region}/region.toml [schedule]:\n"
            f"# the {kind} cycle for {region} alone. Do not edit: change the region's [schedule]\n"
            f"# and run runner/schedule/install.sh again.\n"
            f"[Unit]\nDescription=FDMR {kind} cycle for {region}\n\n"
            f"[Timer]\nOnCalendar={on_calendar(v)}\n{delay}Persistent=true\n"
            f"Unit=fdmr-cycle@{kind}:{region}.service\n\n"
            f"[Install]\nWantedBy=timers.target\n")


def units(regions_dir: str | Path) -> dict[str, str]:
    """Every region's timers, {file name: text}, after checking the timetable."""
    all_ = schedules(regions_dir)
    bad = clashes(all_)
    if bad:
        raise ValueError("the regions' cycles are not staggered: " + "; ".join(bad))
    return {f"{TIMER_PREFIX}{r}-{k}.timer": timer(r, k, v) for r, s in all_.items() for k, v in s.items()}


def table(regions_dir: str | Path) -> str:
    """The timetable, one line per region and kind."""
    rows = []
    for r, s in schedules(regions_dir).items():
        for k, v in s.items():
            rows.append(f"{r:16s} {k:8s} {on_calendar(v)}")
    return "\n".join(rows)


def main(argv: list[str] | None = None) -> int:
    a = sys.argv[1:] if argv is None else argv
    if len(a) == 2 and a[0] == "check":
        bad = clashes(schedules(a[1]))
        for b in bad:
            print(b)
        return 1 if bad else 0
    if len(a) == 2 and a[0] == "table":
        print(table(a[1]))
        return 0
    if len(a) == 2 and a[0] == "regions":
        print(" ".join(schedules(a[1])))
        return 0
    if len(a) == 3 and a[0] == "units":
        out = Path(a[2])
        for name, text in units(a[1]).items():
            (out / name).write_text(text, encoding="utf-8")
            print(name)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
