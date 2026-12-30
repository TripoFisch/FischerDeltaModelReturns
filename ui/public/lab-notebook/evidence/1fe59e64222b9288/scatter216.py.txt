"""Independent wet-label checks with one repeat-orbit radar instrument."""

import numpy as np
from sources216 import CACHE, HERE, report, digest
from geometry216 import masks
from banks216 import score, fields, inputs, majority, METRICS
from rtc216 import document, DOC, match, read_window


def evaluate():
    doc = document()
    assert (
        "calibrated intensity" in doc["description"]
        and "gamma intensity" in doc["description"]
    )
    optics = inputs()
    labels = {}
    records = {}
    for item, row in match():
        day = row["matched_scene"][17:25]
        date = day[:4] + "-" + day[4:6] + "-" + day[6:]
        assert date == row["utc"][:10]
        scene = optics[date]
        case = records[date] = dict(
            stage_m=scene["stage"],
            id=item["id"],
            track=42,
            lag_h=row["lag_h"],
            delta_m=row["stage_delta_m"],
            source={},
            medians={},
            scores={},
        )
        ok, y = scene["agreement"]
        samples = {}
        valid = np.ones_like(ok)
        for band in ("vv", "vh"):
            a, rcpt = read_window(item, band)
            case["source"][band] = rcpt
            data = fields(a.astype(float))
            keep = np.isfinite(data) & (data > 0)
            valid &= keep.sum(axis=(1, 3)) >= 5
            assert keep.all()
            samples[band] = np.median(data, axis=(1, 3))
            samples[band + "_db"] = 10 * np.log10(samples[band])
        samples["joint_db"] = 0.5 * (samples["vv_db"] + samples["vh_db"])
        for key, v in samples.items():
            dry, wet = (v[ok & valid & (y == k)] for k in (0, 1))
            assert min(dry.size, wet.size) >= 30
            d, w = float(np.median(dry)), float(np.median(wet))
            case["medians"][key] = dict(
                dry=d, wet=w, mid=(d + w) / 2, wet_n=len(wet), dry_n=len(dry)
            )
        labels[date] = samples, valid
    assert len(records) == 5
    _, m = masks()
    static = majority(m["area"])
    for date, row in records.items():
        values, valid = labels[date]
        train = [day for day in records if day[:4] != date[:4]]
        assert len(train) >= 2
        row["training"] = train
        row["thresholds"] = {}
        predictions = {"polygon": static}
        for key, v in values.items():
            prev = [records[day]["medians"][key] for day in train]
            if any(e["wet"] >= e["dry"] for e in prev):
                row["thresholds"][key] = None
                continue
            cut = float(np.median([e["mid"] for e in prev]))
            row["thresholds"][key] = cut
            predictions[key] = v < cut
        for k in ("agreement", "qa"):
            visible, water = optics[date][k]
            row["scores"][k] = {
                name: score(visible & valid, water, pred)
                for name, pred in predictions.items()
            }
    peak = max(records, key=lambda k: records[k]["stage_m"])
    status = {}
    for name in ("vv", "vh", "vv_db", "vh_db", "joint_db"):
        rows = {day: v["scores"]["agreement"] for day, v in records.items()}
        support = [d for d, r in rows.items() if name in r]
        wins = [d for d in support if rows[d][name][4] < rows[d]["polygon"][4]]
        passes = (
            len(support) == 5
            and min(rows[d][name][5] for d in support) >= 0.70
            and len(wins) >= 3
            and peak in wins
        )
        status[name] = dict(supported=support, lower_errors=wins, passes=passes)
    return dict(
        collection=DOC,
        source=digest(CACHE / "radar-catalog.json"),
        columns=METRICS,
        paired=digest(HERE / "pairs.json"),
        peak=peak,
        tests=records,
        results=status,
    )


if __name__ == "__main__":
    assert __debug__
    data = evaluate()
    for date, row in data["tests"].items():
        print(date, {k: [v[4], v[5]] for k, v in row["scores"]["agreement"].items()})
    print({k: v["passes"] for k, v in data["results"].items()})
    report(data, "radar")
