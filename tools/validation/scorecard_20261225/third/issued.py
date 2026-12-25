"""Score the Puget point product as published, never by rerunning it with later data."""

import argparse
import json
import sqlite3
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "python"))
from fdmr_runner.ledger import _made
from stage import interpolate
from support import records, stamp, stats

SITES = ("9447130", "9446484", "9445958")


def review(ledger, store, start, as_of):
    """Rate only retained default issues with receipts. Nominal leads are from issue,
    effective leads from publication. Missing sites count against availability.
    """
    sql = """SELECT c.cycle,c.recorded,r.published,c.made
        FROM cycles c JOIN publication_receipts r USING(cycle,kind)
        WHERE c.kind='live' AND r.published>=? AND r.published<=?
        ORDER BY r.published"""
    buckets = {}
    for cycle, recorded, published, raw in ledger.execute(sql, (start, as_of)):
        d = _made(raw)
        if not d or not d.get("publication_token") or d.get("region") != "puget-sound":
            continue
        if recorded > published or stamp(d["now"]) != cycle:
            raise ValueError("inconsistent issue receipt")
        v = d["model_version"]
        key = "/".join(v[x] for x in ("code", "region", "calibration"))
        entry = buckets.setdefault(
            key, {"published": 0, "absent": 0, "expired": 0, "pending": 0, "valid": []}
        )
        entry["published"] += 1
        f = next(
            (r.get("gauge_forecast") for r in d["reaches"] if r["id"] == "tidal"), None
        )
        if f is None:
            entry["absent"] += 9
            continue
        issued = stamp(f["issued"])
        cutoff = stamp(f["cutoff"])
        if not (
            f["datum"] == "NAVD"
            and f["inlet"] == "9444900"
            and issued <= recorded
            and issued - cutoff == 1800
            and 0 <= cutoff - stamp(f["inlet_observation"]) <= 720
            and len(f["valid"]) == 3
        ):
            raise ValueError("invalid inlet clock or datum")
        rows = {s["site"]: s for s in f["stations"]}
        if len(rows) != len(f["stations"]) or not set(rows).issubset(SITES):
            raise ValueError("unexpected station")
        for site in SITES:
            s = rows.get(site)
            if not s:
                entry["absent"] += 3
                continue
            if not (
                0 <= cutoff - stamp(s["last_observation"]) <= 720
                and len(s["table_m"]) == len(s["level_m"]) == 3
            ):
                raise ValueError("invalid station record")
            for h, (t, model, base) in enumerate(
                zip(f["valid"], s["level_m"], s["table_m"], strict=True), 1
            ):
                target = stamp(t)
                if target != issued + 3600 * h or not np.isfinite([model, base]).all():
                    raise ValueError("invalid lead")
                if target <= published:
                    entry["expired"] += 1
                elif target > as_of:
                    entry["pending"] += 1
                else:
                    entry["valid"].append(
                        (site, h, target, model, base, target - published)
                    )
    for entry in buckets.values():
        valid = entry.pop("valid")
        entry["due"] = len(valid)
        entry["paired"] = 0
        entry["scores"] = {}
        for site in SITES:
            targets = [x[2] for x in valid if x[0] == site]
            if not targets:
                continue
            obs = records(
                "noaa-tides",
                site,
                "water_level",
                min(targets) - 360,
                min(max(targets) + 360, as_of) + 1,
                "m",
                path=store,
            )
            points = [(t, y) for t, y, q in obs if q == "NAVD"]
            for h in (1, 2, 3):
                pairs = [x[2:] for x in valid if x[:2] == (site, h)]
                if not pairs:
                    continue
                targets, model, base, seconds = np.array(pairs).T
                measured = interpolate(points, targets, 360)
                ok = np.isfinite(measured)
                entry["paired"] += int(ok.sum())
                entry["scores"][f"{site}/{h}h"] = {
                    "due": len(pairs),
                    "effective_lead_min": [
                        round(float(x) / 60, 2)
                        for x in (min(seconds), np.median(seconds), max(seconds))
                    ],
                    "table_m": stats(measured, base),
                    "forecast_m": stats(measured, model),
                }
        assert entry["published"] * 9 == sum(
            entry[k] for k in ("absent", "pending", "expired", "due")
        )
    return buckets


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ledger", type=Path)
    p.add_argument("store", type=Path)
    p.add_argument("from_utc")
    p.add_argument("through_utc")
    args = p.parse_args()
    with sqlite3.connect(
        args.ledger.resolve().as_uri() + "?mode=ro", uri=True
    ) as ledger:
        result = review(
            ledger, args.store, stamp(args.from_utc), stamp(args.through_utc)
        )
    print(json.dumps(result, indent=2, allow_nan=False))
