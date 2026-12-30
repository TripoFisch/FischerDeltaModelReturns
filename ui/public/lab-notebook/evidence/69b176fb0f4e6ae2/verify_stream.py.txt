"""Replay tied and late packets on the frozen effective clocks."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from frontier import panels
from packet_cases import packet
from packet_stream import CAPACITY, PacketStream
from receipts import save
from river_review import ReviewStream
from warning_clock import merge

BASE = (
    Path(__file__).resolve().parents[1]
    / "budget216_packetreview_20261230"
    / "results.json"
)


def batches(p, clock):
    available = p.ready(None) if clock == "surviving" else packet(p.ready(0), 180)
    idx = np.flatnonzero(available <= p.end)
    order = idx[np.argsort(available[idx], kind="stable")]
    for t, start, n in zip(
        *np.unique(available[order], return_index=True, return_counts=True), strict=True
    ):
        yield (
            int(t),
            [(int(p.stamp(i)), float(p.x[i])) for i in order[start : start + n]],
        )


def compare(p, clock):
    auditor = PacketStream()
    control = ReviewStream()
    origin = p.stamp(p.start)
    row = dict.fromkeys(
        (
            "batches",
            "received",
            "outside",
            "current",
            "natural",
            "natural_current",
            "supported",
            "supported_current",
        ),
        0,
    )
    peak = 0
    for t, packet_rows in batches(p, clock):
        row["batches"] += 1
        answer = auditor.accept(t, reversed(packet_rows))
        expected = control.accept(t, packet_rows)
        if answer.current != expected:
            raise ArithmeticError("Current decision changed")
        peak = max(peak, auditor.size)
        known = dict(packet_rows)
        reviewed = (*answer.historical, *([answer.current] if answer.current else []))
        times = [v.measured_at for v in reviewed] + list(answer.outside_retention)
        if sorted(times) != sorted(known):
            raise ArithmeticError("Measurement accounting")
        row["outside"] += sum(stamp > origin for stamp in answer.outside_retention)
        for item in reviewed:
            if item.available_at != t or known[item.measured_at] != item.reading:
                raise ArithmeticError("Altered measurement")
            if item.measured_at <= origin:
                continue
            row["received"] += 1
            row["natural"] += int(item.status == "review")
            row["supported"] += int(item.supported)
            if item is answer.current:
                row["current"] += 1
                row["natural_current"] += int(item.status == "review")
                row["supported_current"] += int(item.supported)
    return row, peak


def study(path):
    base = json.loads(BASE.read_bytes())["sites"]
    bank = list(panels(path))
    result = {}
    for clock in ("surviving", "180"):
        seen = {}
        limit = 0
        for p in bank:
            row, peak = compare(p, clock)
            seen.setdefault(p.site, []).append(row)
            limit = max(limit, peak)
        sites = {k: merge(v) for k, v in seen.items()}
        for site, s in sites.items():
            ref = base[site][clock]
            if any(
                ref[k] != s[k]
                for k in ("current", "natural_current", "supported_current")
            ):
                raise ValueError("Current count")
            if ref["measurements"] != s["received"] + s["outside"]:
                raise ArithmeticError("Missing receipt")
            s["warnings_not_recovered"] = ref["natural"] - s["natural"]
            s["support_not_recovered"] = ref["supported"] - s["supported"]
            if not (
                0 <= s["warnings_not_recovered"] <= s["outside"]
                and 0 <= s["support_not_recovered"] <= s["outside"]
            ):
                raise ArithmeticError("Unexplained difference")
        if limit > CAPACITY:
            raise ArithmeticError("Buffer growth")
        result[clock] = {
            "peak_history_slots": limit,
            "sites": sites,
            "all": merge(list(sites.values())),
        }
    return result


if __name__ == "__main__":
    data = study(sys.argv[1])
    save(data, sys.argv[2])
    for c, z in data.items():
        print(c, z["peak_history_slots"], z["all"])
