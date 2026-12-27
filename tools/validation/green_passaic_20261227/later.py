"""Evaluate the separate December 14–23 forecast continuation and matched-issue trials."""

import argparse
import hashlib
import json
import math
from pathlib import Path

from intake_rivers import DAY, H, load_hml, save, stamp, valid
from river_trial import HERE, INPUTS, SCHEDULE, KCFS, read, stats, trial, windows

FIRST = stamp("2026-12-14 00:00")
END = stamp("2026-12-27 06:00")
OFFICIAL = ["official", "held", "trial"]
ISSUED = ["model", "held", "old", "trial"]


def prepare(path):
    source = path / "hml-later.csv"
    (receipt,) = map(json.loads, (path / "fetch.jsonl").read_bytes().splitlines())
    raw = source.read_bytes()
    assert receipt["name"] == source.name and hashlib.sha256(raw).hexdigest() == receipt["sha256"]
    records = load_hml({"hml-nj.csv": raw, "hml-wa.csv": b""})
    archive = {
        lid: [dict(issued=t, valid=valid(pts, t), kcfs=pts) for t, pts in sorted(records[lid].items())]
        for lid in ["PINN4", "LTFN4", "CAMN4"]
    }
    save(HERE / "later-inputs.json", dict(receipt=receipt, issues=archive))


def latest(rows, origin, delay, maximum):
    """Apply both age bounds to issue time before checking its values."""
    candidates = [x for x in rows if delay * H <= origin - x["issued"] <= maximum * H]
    if not candidates:
        return None, []
    chosen = max(candidates, key=lambda d: d["issued"])
    points = chosen["kcfs"]
    if not chosen["valid"] or not points[0][0] <= origin <= points[-1][0]:
        return None, []
    return chosen["issued"], points


def blend(old, model, hours_past):
    if hours_past <= 0:
        return old
    if hours_past >= 12:
        return model
    return old + (model - old) * (hours_past / 12)


def beats(row, ratio, controls):
    return row["n"] > 0 and row["trial"]["rmse"] <= ratio * min(row[k]["rmse"] for k in controls)


def summarize(rows, starts, aligned):
    fields = OFFICIAL if aligned else ISSUED
    summary = windows(rows, fields)
    summary["through"] = stats([r for r in rows if r["part"] == "before"], fields)
    summary["later"] = stats([r for r in rows if r["part"] in {"transition", "restored"}], fields)
    count = sum(s["supported"] for s in starts)
    summary["supported_starts"] = count
    summary["support"] = count >= 4
    if aligned:
        summary["improved"] = beats(summary["all"], 0.95, ["official", "held"])
        summary["guards"] = all(beats(day, 1.05, ["official", "held"]) for day in summary["daily"][:3])
    else:
        for part in ["transition", "restored", "unavailable"]:
            summary[part] = stats([r for r in rows if r["part"] == part], fields)
        summary["improved"] = beats(summary["through"], 0.95, ["model", "held"])
        summary["guards"] = beats(summary["later"], 1.05, ["model"])
    summary["passes"] = summary["support"] and summary["improved"] and summary["guards"]
    return summary


def evaluate_site(lid, saved, issues, aligned, age):
    assert len(saved) == 10
    starts, rows = [], []
    lag = INPUTS[lid][1] * H
    for i, s in enumerate(saved):
        day = FIRST + i * DAY
        if "reason" in s:
            starts.append(dict(**s, supported=False))
            continue
        assert s["origin"] == min(s["issue"], s["recorded"]) and s["measured"] <= s["origin"]
        assert s["written"] <= s["recorded"] <= s["published"]
        origin = s["official_issue"] if aligned else s["origin"]
        assert day <= origin < day + DAY
        if aligned:
            assert s["published"] <= origin and origin - s["measured"] <= 12 * H
            own = next(r for r in issues[lid] if day <= r["issued"] < day + DAY)
            assert own["valid"] and own["issued"] == origin
            official = dict(own["kcfs"])
        start = origin if aligned else s["published"]
        made, pts = latest(issues["CAMN4"], origin, age, 36 if aligned else 24)
        boundary = pts[-1][0] + lag if pts else None
        anchor = {"held": s["held"], "origin": s["measured"] if aligned else origin}
        taken = []
        for pair in s["pairs"]:
            t = pair[0]
            assert start < t <= min(END, start + (3 if aligned else 14) * DAY)
            part = (
                "unavailable"
                if not pts
                else "before"
                if t <= boundary
                else "transition"
                if t < boundary + 12 * H
                else "restored"
            )
            corrected = trial(anchor, pts, lag, t)
            if aligned:
                _, value = pair
                assert t % H == 0 and t in official
                errors = dict(
                    official=official[t] * KCFS - value, held=s["held"] - value, trial=corrected - value
                )
            else:
                _, observed, model, value = pair
                assert abs(observed - t) <= 1800 and start < observed <= END
                proposed = blend(corrected, model, (t - boundary) / H) if pts else model
                errors = dict(
                    model=model - value, held=s["held"] - value, old=corrected - value, trial=proposed - value
                )
            taken.append(dict(start=start, day=(t - start - 1) // DAY + 1, part=part, errors=errors))
        if aligned:
            supported = bool(pts and len(taken) >= 10)
        elif pts:
            scheduled = sum(start < s["issue"] + t <= boundary for t in SCHEDULE)
            n = sum(x["part"] == "before" for x in taken)
            supported = bool(scheduled and n >= math.ceil(0.8 * scheduled) and n < len(taken))
        else:
            supported = False
        rows.extend(taken)
        starts.append(
            dict(
                start=start,
                origin=origin,
                anchor_time=s["measured"],
                driver_issue=made,
                last_arrival=boundary,
                supported=supported,
                metrics=stats(taken, OFFICIAL if aligned else ISSUED),
            )
        )
    cuts = [
        summarize(
            [r for r in rows if r["start"] in {s.get("start") for s in starts[a:b]}], starts[a:b], aligned
        )
        for a, b in [(0, 5), (5, 10)]
    ]
    combined = summarize(rows, starts, aligned)
    # Only the two chronological halves set the performance gates.
    for key in ("support", "improved", "guards", "passes"):
        combined.pop(key)
    result = dict(starts=starts, splits=cuts, combined=combined, passes=all(x["passes"] for x in cuts))
    if not aligned:
        result["continuation_guard"] = beats(combined["later"], 1.0, ["old"])
        result["passes"] = result["passes"] and result["continuation_guard"]
    return result


def evaluate():
    path = HERE / "later-pairs.json"
    assert (
        hashlib.sha256(path.read_bytes()).hexdigest()
        == "dfe14bdd9ab8adbfe5d53a2f21f42181fa32688cf7d2bbd90180369f1a9bc82a"
    )
    gauges = read(path)
    archive = read(HERE / "later-inputs.json")["issues"]
    assert set(gauges) == {"PINN4", "LTFN4"}
    for rows in archive.values():
        assert all(r["valid"] == valid(r["kcfs"], r["issued"]) for r in rows)
        assert [r["issued"] for r in rows] == sorted(set(r["issued"] for r in rows))
    report = {}
    for label, aligned in [("issued", False), ("aligned", True)]:
        stations = {
            lid: {
                str(age): evaluate_site(lid, record[label], archive, aligned, age)
                for age in ([6] if aligned else [1, 6])
            }
            for lid, record in gauges.items()
        }
        report[label] = dict(
            stations=stations, passed=all(row["passes"] for s in stations.values() for row in s.values())
        )
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--raw", type=Path)
    args = p.parse_args()
    if args.raw:
        prepare(args.raw)
    result = evaluate()
    save(HERE / "later-results.json", result)
    for label, section in result.items():
        print(label, section["passed"])
        for site, ag in section["stations"].items():
            for age, q in ag.items():
                print(
                    site,
                    age,
                    q["passes"],
                    q.get("continuation_guard"),
                    [(r["supported_starts"], r["improved"], r["guards"]) for r in q["splits"]],
                )
                for part in ["all", "through", "later", "transition", "restored"]:
                    if part not in q["combined"]:
                        continue
                    row = q["combined"][part]
                    print(
                        part,
                        row["n"],
                        [
                            round(row[k]["rmse"], 3)
                            for k in (OFFICIAL if label == "aligned" else ISSUED)
                            if k in row
                        ],
                    )
