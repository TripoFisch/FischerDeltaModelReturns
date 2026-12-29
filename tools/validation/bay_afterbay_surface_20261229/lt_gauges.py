"""Compare overpasses against river gauges. This diagnostic cannot verify a release forecast."""

import os
import sys
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from pathlib import Path
from unittest.mock import patch

import collect_spawn
import numpy as np
import of_sources
from prepare_spawn import records, times

from lt_catalog import HERE, ROOT, YEARS, check, digest, read, save, seal
from lt_mask import retrieve

TS = Path(os.environ["TS"])
BIO = Path(os.environ["BIO"])
OBS = Path(os.environ["BIOCACHE"])
OUT = Path(os.environ["OFRAW"])
HOUR = 3600
DAY = 24 * HOUR
ACTIVE = (2023, 2024, 2026)


def data(y, civil):
    if y in ACTIVE:
        with patch.object(of_sources, "CACHE", OUT):
            t, a, _ = of_sources.unpack(y, civil)
    else:
        with patch.object(collect_spawn, "CACHE", OBS):
            t, h, b = records(y, "civil" if civil else "main")
        a = {"FTA": h[:, 5], "FRA": h[:, 12], "FTAflag": b[:, 5], "FRAflag": b[:, 12]}
    hours = t[:, None] - HOUR * np.arange(23, -1, -1)
    return hours.ravel(), {k: v.ravel() for k, v in a.items()}


def moment(t, a, i):
    def clean(name):
        if name not in a or not np.isfinite(a[name][i]) or a[name + "flag"][i]:
            return None
        return float(a[name][i])

    m = {k: clean(k) for k in ("FTA", "FRA", "TFB20", "ORF20", "TAB272", "THA")}
    mixed, up, gate, hatch, out, total = m.values()
    answer = {"utc": dated(t[i]), **m}
    if mixed is None or up is None:
        return answer | {"reason": "unavailable temperature"}
    answer.update(bracket=mixed - up)
    if any(v is None for v in (gate, hatch, out, total)):
        return answer | {"reason": "unavailable volume"}
    if min(gate, hatch, out) < 0 or total <= 0 or gate + hatch + out <= 0:
        return answer | {"reason": "nonpositive"}
    fraction = out / (gate + hatch + out)
    gap = (gate + hatch + out) / total - 1
    answer.update(share=fraction, relative_gap=gap)
    if abs(gap) > 0.1 or fraction < 0.2:
        return answer | {"reason": "share or volume closure"}
    # Conditional on perfect mixing, no travel delay and no net heat.
    estimate = up + (mixed - up) / fraction
    return answer | {
        "reason": "conditional only",
        "proxy": estimate,
        "thermometer_stress": 0.3 * (2 - fraction) / fraction,
    }


def dated(t):
    return datetime.fromtimestamp(float(t), UTC).isoformat()


def align(series, scene, surface):
    t, a = series
    stamp = datetime.fromisoformat(scene["stamp"]).timestamp()
    n = np.argmin(abs(t - stamp))
    assert abs(t[n] - stamp) <= 1800 and 0 < n < len(t) - 1
    points = [moment(t, a, n + i) for i in (-1, 0, 1)]
    ref = points[1]
    values = {}
    for key in ("south", "middle", "north", "pooled"):
        s = surface[key]
        if "median" not in s:
            continue
        x = s["median"]
        deltas = {
            k: x - ref[k] for k in ("FTA", "FRA", "proxy") if ref.get(k) is not None
        }
        if "proxy" in deltas:
            q = ref["thermometer_stress"]
            deltas.update(
                bounded_gap=[s["low"] - ref["proxy"] - q, s["high"] - ref["proxy"] + q]
            )
        values[key] = deltas
    return {
        "acquired": scene["stamp"],
        "offset_seconds": float(t[n] - stamp),
        "earlier": points[0],
        "nearest": points[1],
        "later": points[2],
        "skin_minus_gauge": values,
    }


def chronology(y, scenes, surfaces):
    timing = {}
    methods = ("acquired", "processed", "catalog", "objects", "evidenced")
    for k, scene in scenes.items():
        _, receipt = retrieve(k, scene)
        lo = datetime.fromisoformat(scene["stamp"]).timestamp()
        proc = (
            datetime.strptime(scene["processed"], "%Y%m%d")
            .replace(tzinfo=UTC)
            .timestamp()
            + DAY
        )
        created = scene["created"]
        tick = datetime.fromisoformat(created).timestamp() if created else None
        last = [lines[0]["modified"] for lines in receipt["transactions"].values()]
        modified = (
            max(parsedate_to_datetime(item).timestamp() for item in last)
            if all(last)
            else None
        )
        times_ = (lo, proc, tick, modified)
        limits = dict(zip(methods[:-1], times_, strict=True))
        limits["evidenced"] = max(times_) if all(times_) else None
        timing[k] = {"bounds": limits, "usable": "median" in surfaces[k]["south"]}
    options = []
    for t in times(y):
        used = {"launch": dated(t)}
        for m in methods:
            cand = [
                k
                for k, r in timing.items()
                if r["usable"]
                and 0 < t - r["bounds"]["acquired"] <= 7 * DAY
                and r["bounds"][m] is not None
                and r["bounds"][m] < t
            ]
            used[m] = (
                max(cand, key=lambda k: timing[k]["bounds"]["acquired"])
                if cand
                else None
            )
        options.append(used)
    count = {k: sum(o[k] is not None for o in options) for k in methods}
    distinct = {k: len({o[k] for o in options if o[k] is not None}) for k in methods}
    assert distinct["evidenced"] < 5
    return {
        "scenes": timing,
        "support": count,
        "distinct": distinct,
        "launches": options,
    }


def compare():
    check("chosen")
    scenes = read("scenes")
    primary = read("surface")["main"]
    for civil in (False, True):
        rows = {}
        clocks = {}
        for y in YEARS:
            items = {k: v for k, v in scenes.items() if k.startswith(str(y))}
            series = data(y, civil)
            for k, v in items.items():
                rows[k] = align(series, v, primary[k])
            if y in ACTIVE and not civil:
                clocks[y] = chronology(y, items, primary)
        save("summer" if civil else "gauges", rows)
        if not civil:
            save("launches", clocks)
    verify = read("gauges")
    print("Conditional only", sum("proxy" in v["nearest"] for v in verify.values()))


def freeze():
    inputs = {}
    for y in YEARS:
        name = f"water-{y}.npz"
        assert digest(TS / name) == read("receipts", TS)["separate"][name]
        inputs["TS/" + name] = digest(TS / name)
        fact = read(f"riffle-{y}", BIO)["H"]
        assert digest(OBS / fact["cache"]) == fact["sha256"]
        inputs["BIOCACHE/" + fact["cache"]] = fact["sha256"]
        if y in ACTIVE:
            with patch.object(of_sources, "CACHE", OUT):
                for tag in of_sources.inputs(y):
                    for ext in (".bin", ".receipt"):
                        inputs["OFRAW/" + tag + ext] = digest(OUT / (tag + ext))
    public = [TS / "receipts.json", *(BIO / f"riffle-{y}.json" for y in YEARS)]
    for module in list(sys.modules.values()):
        name = getattr(module, "__file__", None)
        if not name:
            continue
        p = Path(name).resolve()
        if (
            p.is_relative_to(ROOT / "tools" / "validation")
            and p.parent != HERE
            and p.suffix == ".py"
        ):
            public.append(p)
    deps = {str(p.relative_to(ROOT)): digest(p) for p in sorted(set(public))}
    seal("evaluated", deps, inputs)


if __name__ == "__main__":
    if sys.argv[1:] == ["compare"]:
        compare()
    elif sys.argv[1:] == ["seal"]:
        freeze()
    else:
        raise RuntimeError("compare or seal")
