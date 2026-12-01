"""The visitors' what-if menu, shared runs and spare-time runs (#159;
specification 3.7 and 7.6), beside the owner's what-ifs (fdmr_runner.whatif).

**The menu** (regions/<id>/whatif_menu.toml): a few changed releases and
each breach site with a standard breach opening now. An item is a what-if
specification made at the time it is asked for: its release or breach from
the start of the current period, the 6-hourly cycle's (`period`).

**Shared runs.** One run per item per period: whoever asks for an item
already run, running or waiting this period gets that run. A finished run
is kept until the period ends (the next 6-hourly cycle), when the forecast
it was made on has moved on; the what-ifs' own keeping (whatif.KEEP) still
applies.

**Who may ask.** The owner, with the key, always. Visitors only where the
region's menu says `visitors_may_ask`: by the owner's decision (#131) the
public puts no load on the runner, so it is off, and visitors see the runs
made in spare time.

**The queue's order:** the owner's what-ifs, then visitors', then spare-time
runs, each oldest first.

**Spare-time runs** (`spare`): when no what-if waits, the host has been
quiet for a sustained stretch and no cycle runs, the worker runs the next
menu item not yet run this period. The host is quiet when every sample of its
processor's use over the last `quiet_min` minutes is below `busy_below`
(a share of all its processors). A sample is taken at each of the worker's
turns (every 5 minutes, runner/schedule/fdmr-whatif-work.timer), from
/proc/stat's counters since the turn before. Inside the runner's container,
/proc/stat may be the container's own view (lxcfs) rather than the whole
host's: `whatif quiet` prints what it reads, to check on the runner.
"""

from __future__ import annotations

import json
import time
import tomllib
from datetime import datetime, timezone
from pathlib import Path

PRIORITY = {"owner": 0, "visitor": 1, "spare": 2}
SAMPLES = "load.json"  # in the jobs' folder: the host's processor use at each turn


def load(region_dir: Path) -> dict | None:
    p = Path(region_dir) / "whatif_menu.toml"
    return tomllib.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def period(now: float, hours: int = 6) -> str:
    """The period a run belongs to: the start of the current block of `hours` (UTC), e.g. 20261201T06Z."""
    t = int(now) // (hours * 3600) * hours * 3600
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y%m%dT%HZ")


def period_start(p: str) -> int:
    return int(datetime.strptime(p, "%Y%m%dT%HZ").replace(tzinfo=timezone.utc).timestamp())


def utc(t: float) -> str:
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def spec(region: str, menu: dict, item_id: str, now: float) -> dict | None:
    """The what-if specification for a menu item, made for the current period; None for no such item."""
    item = next((i for i in menu.get("item", []) if i["id"] == item_id), None)
    if item is None:
        return None
    hours = int(menu.get("period_h", 6))
    start = utc(period_start(period(now, hours)))
    c = item["change"]
    if c == "dam-release":
        edit = {"change": c, "reach": item["reach"], "flow_m3s": float(item["flow_m3s"]), "from": start,
                "to": utc(period_start(period(now, hours)) + 3600 * int(item["hours"])) if item.get("hours") else None}
    elif c == "levee-breach":
        edit = {"change": c, "island": item["island"], "at": start}
    elif c == "river-breach":
        edit = {"change": c, "site": item["site"], "at": start}
    else:
        raise ValueError(f"menu item {item_id}: a change the menu does not offer ({c})")
    return {"format": "fdmr-model-edit", "version": [0, 1], "region": region, "title": item["title"],
            "created": utc(now), "base": {"menu": item_id}, "edits": [edit], "run": "menu"}


def job_of(jobs: Path, region: str, item_id: str, per: str, status) -> dict | None:
    """This period's run of a menu item, if any not failed: the shared run."""
    if not jobs.exists():
        return None
    for p in sorted(jobs.glob("*/status.json"), reverse=True):
        st = status(p.parent.name, jobs)
        m = (st or {}).get("menu") or {}
        if m.get("region") == region and m.get("item") == item_id and m.get("period") == per and st.get("status") != "failed":
            return st
    return None


def state(jobs: Path, region: str, menu: dict, now: float, status, queued: list[str]) -> dict:
    """The menu as a visitor sees it: each item and its run this period."""
    per = period(now, int(menu.get("period_h", 6)))
    items = []
    for i in menu.get("item", []):
        st = job_of(jobs, region, i["id"], per, status)
        row = {"id": i["id"], "title": i["title"], "change": i["change"], "state": "none"}
        if st:
            row.update(state=st["status"], whatif=st["id"])
            if st["status"] == "queued" and st["id"] in queued:
                row["place"] = queued.index(st["id"]) + 1
        items.append(row)
    return {"format": "fdmr-whatif-menu", "region": region, "period": per, "visitors_may_ask": bool(menu.get("visitors_may_ask")),
            "note": menu.get("note", ""), "items": items}


# --- The host's quiet ------------------------------------------------------------------------------

def cpu_counters(path: str = "/proc/stat") -> tuple[int, int] | None:
    """(busy, total) jiffies from the first line of /proc/stat; None where there is none."""
    try:
        f = Path(path).read_text().split("\n")[0].split()
    except OSError:
        return None
    if not f or f[0] != "cpu":
        return None
    v = [int(x) for x in f[1:]]
    idle = v[3] + (v[4] if len(v) > 4 else 0)  # idle and iowait
    return sum(v) - idle, sum(v)


def sample(jobs: Path, now: float | None = None, counters=cpu_counters, keep_s: int = 3 * 3600) -> list[dict]:
    """Take a sample of the processors' use since the last turn; returns the samples kept."""
    now = time.time() if now is None else now
    p = jobs / SAMPLES
    have = json.loads(p.read_text()) if p.exists() else {"last": None, "samples": []}
    c = counters()
    if c and have.get("last"):
        busy0, total0 = have["last"]
        if c[1] > total0:
            have["samples"].append({"t": int(now), "busy": round((c[0] - busy0) / (c[1] - total0), 3)})
    have["last"] = list(c) if c else None
    have["samples"] = [s for s in have["samples"] if s["t"] > now - keep_s]
    jobs.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(have))
    return have["samples"]


def quiet(samples: list[dict], now: float, busy_below: float, quiet_min: int, turn_s: int = 300) -> bool:
    """Whether every sample over the last `quiet_min` minutes is below `busy_below`, with the stretch covered."""
    window = [s for s in samples if s["t"] > now - 60 * quiet_min]
    covered = window and min(s["t"] for s in window) <= now - 60 * quiet_min + turn_s + 60
    return bool(covered) and all(s["busy"] < busy_below for s in window)


def next_spare(code: Path, jobs: Path, now: float, status) -> tuple[str, str] | None:
    """The next (region, item) to run in spare time: in each region's menu order, the first not run this period."""
    for rp in sorted((code / "regions").glob("*/whatif_menu.toml")):
        menu = load(rp.parent) or {}
        if not (menu.get("spare") or {}).get("enabled"):
            continue
        per = period(now, int(menu.get("period_h", 6)))
        for i in menu.get("item", []):
            if job_of(jobs, rp.parent.name, i["id"], per, status) is None:
                return rp.parent.name, i["id"]
    return None


def spare_settings(code: Path) -> tuple[float, int] | None:
    """The strictest quiet settings of the regions that run their menus in spare time; None if none does."""
    got = [(m.get("spare") or {}) for rp in sorted((code / "regions").glob("*/whatif_menu.toml")) if (m := load(rp.parent))]
    got = [s for s in got if s.get("enabled")]
    if not got:
        return None
    return min(float(s.get("busy_below", 0.25)) for s in got), max(int(s.get("quiet_min", 30)) for s in got)
