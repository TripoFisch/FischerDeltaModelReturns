"""Offline synthetic producer for the long marine refresh test.

The service cannot call a real toolbox. The product identity, actual FDF
contents and all existing source bytes are verified independently on disk.
"""

from __future__ import annotations

import json
import time
from datetime import datetime
from hashlib import sha256
from pathlib import Path

import fdmr_py
import numpy as np
from renewal_policy import frozen_sea, policy
from test_sea import REGION, T0, Toolbox, h5py

H = 3600
CASES = (
    "ordinary",
    "velocity",
    "transport_after_rejection",
    "transport_only",
    "late_extension",
    "different_failure",
    "budget",
    "history",
)
LETTER = {"currents": "C", "salinity": "S", "temperature": "T", "level": "L"}


def issue_hours(case):
    if case not in CASES:
        raise ValueError(case)
    if case == "ordinary":
        return [0, 1, 10, 20, 30, 40, 50]
    return [0, *range(10, 52)]


def end_hour(case, hour):
    if hour < 10:
        return 24
    if case == "late_extension":
        if hour < 15:
            return 48
        if hour < 31:
            return 72
    return 96


def disturbance(case, hour, kind):
    if hour < 10:
        return ""
    if case in ("velocity", "history") and hour < 50:
        if hour == 13:
            return "down"
        if kind == "currents":
            return "velocity"
    if case == "transport_after_rejection" and hour == 10 and kind == "temperature":
        return "surface"
    if (
        case in ("transport_after_rejection", "transport_only")
        and hour < 50
        and kind == "temperature"
    ):
        return "down"
    if case == "late_extension" and hour < 40 and kind == "salinity":
        return "column"
    if case in ("different_failure", "budget") and hour < 25 and kind == "salinity":
        return "column"
    if case == "different_failure" and 25 <= hour < 37 and kind == "level":
        return "down"
    return ""


class Service(Toolbox):
    """An explicit callback for all command invocations, including time range."""

    def __init__(self, case, cfg):
        super().__init__(T0 + 24 * H)
        self.case = case
        self.datasets = {v["id"]: k for k, v in cfg["datasets"].items()}
        self.serial = 0
        self.tick(0)

    def tick(self, hour):
        self.hour = hour
        self.end = T0 + end_hour(self.case, hour) * H
        self.requests = []
        self.failed = []
        self.bad = []
        self.transferred = 0
        self.descriptions = 0
        self.static = 0
        self.calls.clear()

    def __call__(self, cmd, **kwargs):
        if cmd[0] != "fixture":
            raise AssertionError("No live provider permitted")
        if cmd[1] == "describe":
            self.descriptions += 1
            return super().__call__(cmd, **kwargs)
        if cmd[1] != "subset":
            raise AssertionError("Unexpected operation")
        kind = self.datasets[cmd[cmd.index("--dataset-id") + 1]]
        if kind == "static":
            self.static += 1
            return super().__call__(cmd, **kwargs)
        fault = disturbance(self.case, self.hour, kind)
        self.requests.append(kind)
        if fault == "down":
            self.failed.append(kind)
            raise OSError("synthetic service outage")
        result = super().__call__(cmd, **kwargs)
        path = (
            Path(cmd[cmd.index("--output-directory") + 1])
            / cmd[cmd.index("--output-filename") + 1]
        )
        if fault:
            self.bad.append(kind)
            with h5py.File(path, "r+") as data:
                if fault == "velocity":
                    data["vo"][...] = -999.0
                elif fault == "surface":
                    data["thetao"][-1, 0, 4, 5] = -999.0
                elif fault == "column":
                    data["so"][0, :, 4, 5] = -999.0
                else:
                    raise AssertionError(fault)
        self.transferred += path.stat().st_size
        return result


class Clock:
    """A fixed clock with a separate one-call budget control."""

    gmtime = staticmethod(time.gmtime)
    strftime = staticmethod(time.strftime)

    def __init__(self, service):
        self.service = service

    def time(self):
        return float(T0 + self.service.hour * H + len(self.service.requests))

    def time_ns(self):
        self.service.serial += 1
        return int(self.time()) * 10**9 + self.service.serial


def hashes(directory):
    return {
        str(p.relative_to(directory)): sha256(p.read_bytes()).digest()
        for p in directory.rglob("*")
        if p.is_file()
    }


def check_product(sea, pub, work, cfg, now, end):
    """Reopen every hour on the exact common grid. Use original time bounds."""
    meta = json.loads((pub / "reach.json").read_bytes())
    wanted = sea.wanted(cfg, now, end)
    done = sea.ledger(work)
    age = cfg["refresh_h"] * H
    receipts = []
    for hour in wanted:
        for kind in sea.KINDS:
            chosen = sea.source(done, kind, int(hour), now, age)
            if chosen is None or not sea.fresh(chosen, hour, now, age):
                raise AssertionError("Stale or unsupported source")
            if hour >= now:
                receipts.append(chosen["fetched"])
    issue = meta["sea_checked"]
    if issue != min(receipts) or not 0 <= now - issue < age or meta["sea_end"] != end:
        raise AssertionError("Changed check time, expired field or missing lead")
    if datetime.fromisoformat(meta["now"]).timestamp() != issue:
        raise AssertionError("Changed consumer timestamp")
    if meta["time"]["step_s"] != H or len(meta["certainty"]) != len(wanted):
        raise AssertionError("Coverage changed")
    for suffix, keys in (
        ("", ("u", "v", "level")),
        (".quality", ("temperature", "salinity", "depth")),
    ):
        times = []
        for day in meta["time"]["days"]:
            file = pub / "sea" / f"{day}{suffix}.fdf"
            _, dims, n, layers, rows, t, step, fields = fdmr_py.read_field_file(
                str(file)
            )
            if (dims, n, layers, step) != (2, meta["elements"], 1, H):
                raise AssertionError("Bad shape")
            stamps = t + step * np.arange(rows)
            times.extend(stamps)
            level = 0.5 * np.sin(2 * np.pi * stamps / 44712.0)
            expected = {
                "u": 1.0 + 0.1 * (2.5 * 3 + 3.5 * 5) / 7.5,
                "v": -0.5,
                "level": level[:, None],
                "temperature": 10.0,
                "salinity": 30.0,
                "depth": 8.0 + level[:, None],
            }
            if set(keys) != {f[0] for f in fields}:
                raise AssertionError("Quantity loss")
            for name, _, values in fields:
                actual = np.asarray(values).reshape(rows, n)
                # FDF uses 65534 quantization intervals and reserves one
                # code for missing values. Allow half a bin and four float32
                # roundoff units for the analytical reference calculation.
                half_bin = np.ptp(expected[name]) / (4 * 32767)
                eps = np.finfo(np.float32).eps
                if not np.isfinite(actual).all() or not np.allclose(
                    actual, expected[name], rtol=4 * eps, atol=half_bin + 4 * eps
                ):
                    raise AssertionError(f"Invalid {name} in synthetic field")
        if not np.array_equal(times, wanted):
            raise AssertionError("Incomplete common forecast")
    return (issue - T0) // H, len(wanted)


def inventory(work, done):
    sources = list((work / "files").glob("*.nc"))
    if sorted(p.name for p in sources) != sorted(e["file"] for e in done):
        raise AssertionError("Ledger mismatch")
    size = sum(p.stat().st_size for p in sources)
    if size != sum(e["bytes"] for e in done):
        raise AssertionError("Byte disagreement")
    return len(sources), size, sum("missing_on_mesh" in e for e in done)


def code(values):
    return "".join(LETTER[k] for k in values)


def scenario(case, label, folder):
    sea = frozen_sea()
    work = folder / "work"
    out = folder / "public"
    cfg = dict(
        sea.load(REGION), box=[3.0, 51.6, 3.3, 51.8], days_back=int(case == "history")
    )
    assert cfg["refresh_h"] == 10
    sea.load = lambda _: cfg
    service = Service(case, cfg)
    sea.time = Clock(service)
    events = {}
    sea.fetch = policy(sea, label, events)
    rows = []
    first = None
    previous_stamps = {}
    previous = {}
    for h in issue_hours(case):
        now = T0 + h * H
        events.clear()
        service.tick(h)
        wanted = sea.wanted(cfg, now, service.end)
        due = sea.to_fetch(cfg, sea.ledger(work), wanted, now)
        deadline = now + 0.5 if case == "budget" and h == 25 else None
        try:
            output = sea.run_once(
                REGION, work, out, "fixture", deadline, now=now, run=service
            )
            state = "published" if output else "held"
        except sea.MissingSeaFields:
            output = None
            state = "unsupported"
        done = sea.ledger(work)
        files, nbytes, rejected = inventory(work, done)
        if service.descriptions != 4 or service.static != int(h == 0):
            raise AssertionError("Unexpected service traffic")
        pub = (out / "latest").resolve()
        if output:
            if pub != output.resolve():
                raise AssertionError("Latest link mismatch")
            issue, count = check_product(sea, pub, work, cfg, now, service.end)
            if h == 0:
                first = pub
                original = hashes(pub)
            if h and case != "ordinary" and hashes(first) != original:
                raise AssertionError("Previous publication changed")
        else:
            if first is None or pub != first or hashes(first) != original:
                raise AssertionError("Failed attempt changed prior output")
            entries = {e["file"]: e["fetched"] for e in done}
            if not previous_stamps.items() <= entries.items():
                raise AssertionError("Old receipt changed")
            issue, count = 0, 0
        if case != "ordinary" and not output:
            old = hashes(work / "files")
            if not previous.items() <= old.items():
                raise AssertionError("Existing source bytes changed")
            previous = old
        if not h:
            previous = hashes(work / "files")
        previous_stamps = {e["file"]: e["fetched"] for e in done}
        requested = service.requests
        if len(requested) > len(due):
            raise AssertionError("Duplicate service requests")
        if deadline and len(requested) > 1:
            raise AssertionError("Deadline exceeded")
        if any(e["fetched"] > now for e in done):
            raise AssertionError("Future source")
        rows.append(
            {
                "case": case,
                "policy": label,
                "hour": h,
                "end": (service.end - T0) // H,
                "state": state,
                "wanted": code(k for k, _, _ in due),
                "requests": code(requested),
                "failed": code(service.failed),
                "malformed": code(service.bad),
                "priority": events.get("priority", ""),
                "screen_rejected": int(events.get("screen_rejected", False)),
                "screen_reused": int(events.get("screen_reused", False)),
                "responses": len(requested) - len(service.failed),
                "good": len(requested) - len(service.failed) - len(service.bad),
                "sent_bytes": service.transferred,
                "files": files,
                "entries": len(done),
                "rejected": rejected,
                "retained_bytes": nbytes,
                "public_issue": issue,
                "coverage_count": count,
                "public_end": (service.end - T0) // H if output else 24,
            }
        )
        if output and h and case != "ordinary":
            break
    if rows[-1]["state"] != "published":
        raise AssertionError("No recovery")
    return rows
