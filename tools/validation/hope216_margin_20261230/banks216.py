"""Apply the unchanged bank solver on independent winters. No target-derived stage."""

import numpy as np

from geometry216 import masks, relief, geometry
from images216 import selected, masks as observations, spectral
from sources216 import HERE, read, digest, report
from storage216 import Storage

METRICS = (
    "count",
    "wet",
    "false_wet",
    "false_dry",
    "wrong",
    "balanced_accuracy",
    "iou",
)


def score(view, truth, pred):
    count = int(view.sum())
    wet = int((truth & view).sum())
    miss = int((view & truth & ~pred).sum())
    false = int((view & ~truth & pred).sum())
    correct = wet - miss
    assert false + miss == np.count_nonzero((pred != truth) & view)
    return [
        count,
        wet,
        false,
        miss,
        miss + false,
        round(1.0 - 0.5 * (miss / wet + false / (count - wet)), 6)
        if 0 < wet < count
        else None,
        round(correct / (wet + false), 6) if wet + false else None,
    ]


def inputs():
    receipts = read(HERE / "scenes.json")["scenes"]
    stages = {
        r["item"]: r for r in read(HERE / "stage.json")["rows"] if r["item"] != "field"
    }
    records = {}
    ref = read(HERE / "reference.json")
    assert ref["consistent"] and not ref["historical_zero_verified"]
    zero = ref["forward"]["usgs"]["converted_m"]
    for item in selected():
        key = item["id"]
        record = receipts[key]
        if not record["eligible"]:
            continue
        ok, buffered, water, origin = observations(item)
        assert origin == record["source"]
        physical, contrast, proof = spectral(item)
        assert proof == record["bands"]
        h = stages[key]["height_ft"]
        assert h["supported"]
        date = record["utc"][:10]
        assert date not in records
        records[date] = dict(
            stage=h["value"] * 0.3048 + zero,
            station=h["value"] * 0.3048,
            discharge=stages[key]["flow_cfs"]["value"] * 0.028316846592,
            qa=(ok, water),
            matched=(ok & physical, water),
            spectral=(ok & physical, contrast),
            buffer=(buffered & physical, contrast),
            agreement=(buffered & physical & (contrast == water), water),
        )
    assert len(records) == 20
    return dict(sorted(records.items()))


def fields(a):
    return a.reshape(66, 3, 100, 3)


def majority(a):
    return fields(a).sum(axis=(1, 3)) >= 5


def critical(z):
    return np.median(fields(z), axis=(1, 3))


def offsets(records, bed):
    # Estimate only one offset, using earlier OR later other winters. It can
    # absorb bed and dynamic errors. It is not an independent survey tie.
    values = {}
    z = critical(bed)
    for day, d in records.items():
        use, wet = d["qa"]
        n = int((use & wet).sum())
        assert 0 < n < use.sum()
        q = np.sort(z[use])
        values[day] = float((q[n - 1] + q[n]) / 2 - d["station"])
    return {
        year: float(np.median([h for date, h in values.items() if date[:4] != year]))
        for year in sorted({day[:4] for day in records})
    }


def profiles(z, m):
    control = np.where(m["barrier"], np.inf, z)
    raw = dict(unrestricted=control, channel_only=np.where(m["tule"], control, np.inf))
    for name, source, block in [
        ("connected", "tule", "barrier"),
        ("wide", "tule", "wide"),
        ("area", "area", "barrier"),
        ("broad", "broad", "barrier"),
    ]:
        raw[name] = geometry(z, m, source, block)[0]
    assert np.all(raw["connected"] >= control) and np.all(
        raw["wide"] >= raw["connected"]
    )
    return raw


def predictions(maps, mask, h):
    result = {"static": majority(mask["area"])}
    for name, surface in maps.items():
        wet = surface < h
        result[name] = majority(wet)
        assert np.array_equal(critical(surface) < h, result[name])
    return result


def summary(results, arm, observation, dates):
    by_day = results["days"]
    out = {}
    keys = by_day[dates[0]][arm][observation].keys()
    for name in keys:
        series = [by_day[k][arm][observation][name] for k in dates]
        n, wet, false, miss, err = [sum(row[i] for row in series) for i in range(5)]
        out[name] = dict(
            count=n,
            measured=wet,
            commission=false,
            omission=miss,
            wrong=err,
            rate=round(err / n, 6),
            balanced=round(float(np.mean([r[5] for r in series if r[5] != None])), 6),
            mean_iou=round(float(np.mean([r[6] for r in series if r[6] != None])), 6),
        )
    return out


def run():
    z = relief()["median"]
    _, m = masks()
    dates = inputs()
    initial = offsets(dates, z)
    surfaces = profiles(z, m)
    ref = surfaces["connected"]
    seed = m["tule"] & ~m["barrier"]
    core = ref[seed]
    fringe = ref[~seed & np.isfinite(ref)]
    curve = Storage(core, fringe, 100.0)
    out = dict(
        reference=digest(HERE / "reference.json"),
        geometry=digest(HERE / "geometry.json"),
        scenes=digest(HERE / "scenes.json"),
        training_offsets_m=initial,
        columns=METRICS,
        days={},
        seasons={},
        budgets={},
        inputs={},
    )
    modes = ("qa", "spectral", "buffer")
    for day, observed in dates.items():
        h = observed["stage"]
        results = out["days"][day] = {}
        out["inputs"][day] = dict(stage_m=h, discharge_m3s=observed["discharge"])
        a, b = curve.volumes(h)
        assert abs(a + b - 100 * np.maximum(0.0, h - ref).sum()) < 1.0e-5 and (
            not a + b or abs(curve.level(a + b) - h) < 1.0e-7
        )
        out["budgets"][day] = dict(source_m3=a, fringe_m3=b)
        for label, target in [
            ("stated", h),
            ("lower", h - 0.12),
            ("higher", h + 0.12),
            ("other_winters", observed["station"] + initial[day[:4]]),
        ]:
            trials = predictions(surfaces, m, target)
            results[label] = {
                key: {k: score(*observed[key], v) for k, v in trials.items()}
                for key in modes
            }
    all_dates = list(dates)
    peak = max(all_dates, key=lambda k: out["days"][k]["stated"]["qa"]["static"][1])
    passed = True
    for period in [*initial, "all"]:
        dateset = [k for k in all_dates if period == "all" or k.startswith(period)]
        stats = out["seasons"][period] = {}
        for level in ("stated", "lower", "higher", "other_winters"):
            stats[level] = {}
            for mode in modes:
                summary_row = summary(out, level, mode, dateset)
                stats[level][mode] = summary_row
                if level != "other_winters":
                    peakdate = out["days"][peak][level][mode]
                    passed &= all(
                        summary_row["connected"]["wrong"] < summary_row[k]["wrong"]
                        and peakdate["connected"][4] <= peakdate[k][4]
                        for k in ("static", "unrestricted")
                    )
    out["peak"] = peak
    out["transfer_passed"] = passed
    return out


if __name__ == "__main__":
    assert __debug__
    result = run()
    print(result["transfer_passed"], result["peak"], result["training_offsets_m"])
    for season, rows in result["seasons"].items():
        print(
            season,
            {k: round(v["rate"] * 100, 2) for k, v in rows["stated"]["qa"].items()},
        )
    for key in ("lower", "higher", "other_winters"):
        print(
            key,
            {
                k: round(v["rate"] * 100, 2)
                for k, v in result["seasons"]["all"][key]["qa"].items()
            },
        )
    report(result, "transfer")
