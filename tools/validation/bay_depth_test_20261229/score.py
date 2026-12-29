"""Join the measurements only after the two prediction passes are sealed."""

import csv

import numpy as np

from frozen import CUTS, sealed
from launches import DATES, DEV, VAL, read, save, source

BAY = VAL / "bay_channels_20261229"
OLDER = VAL / "bay_depth_travel_20261229"
BANDS = {"whole": (0, 336), "five": (0, 120), "week2": (168, 336), "d14": (312, 336)}


def timestamp(c):
    receipt = read("launches.json")["receipts"][c]
    return receipt["issue"] + 900 * np.arange(1, 1 + receipt["n"])


def load(c, cut):
    t = timestamp(c)
    p = {}
    for tag in ("meter", "hydro"):
        receipt = read(tag + ".json")["cases"][c][cut]
        assert receipt["end"] == t[0] - 900 * (1 + CUTS[cut])
        data = sealed(tag, c, cut, receipt)
        np.testing.assert_array_equal(data.pop("clock"), t)
        assert not set(p).intersection(data)
        p.update(data)
    return p


def labels(c):
    t = timestamp(c)
    _, _, f, _ = source(c)
    with np.load(f) as z:
        assert z["names"].tolist() == read("launches.json")["receipts"][c]["names"]
        assert np.array_equal(t, z["t"])
        return z["actual"], z["hold"], z["names"].tolist()


def measures(p, y, mask):
    d = {tag: x - y for tag, x in p.items()}
    n = mask.sum(0)
    den = np.maximum(n, 1)

    def value(x):
        return np.where(mask, x, 0.0).sum(0) / den

    return {key: (np.sqrt(value(x * x)), value(x)) for key, x in d.items()}


def pair(b):
    return np.isfinite(b)


def vrow(allv, j, field):
    return {
        k: round(float(v[field][j]), 6) for k, v in allv.items() if pair(v[field][j])
    }


def compare(ref, test):
    np.testing.assert_allclose(float(ref), float(test), rtol=1.0e-7, atol=1.0e-4)


def previous():
    with (BAY / "levels-stations.csv").open() as f:
        controls = {
            (r["case"], r["station"], r["band"], r["method"]): r
            for r in csv.DictReader(f)
            if r["case"] in DATES
            and r["method"] in ("base", "usual_fading", "usual_steady")
            and r["band"] in BANDS
        }
    earlier = {
        (r["case"], r["index"], r["band"]): r
        for r in read(OLDER / "flushing.json")["rows"]
    }
    return controls, earlier


def join():
    controls, earlier = previous()
    results, delay, daily = [], [], []
    holdinfo = {}
    for c in DATES:
        p = {cut: load(c, cut) for cut in CUTS}
        y, held, names = labels(c)
        h = (np.arange(len(y)) + 1) * 0.25
        holdinfo[c] = {}
        for cut, fields in p.items():
            eligible = read("meter.json")["cases"][c][cut]["metadata"]["eligible"]
            if cut == "nominal":
                fields["archive"] = np.broadcast_to(held, y.shape)
            for ctrl in ("recent", "exact"):
                v = fields[ctrl][0]
                matched = np.isfinite(v + held)
                delta = abs(v[matched] - held[matched])
                if cut == "nominal":
                    holdinfo[c][ctrl] = {
                        "same": int((delta < 0.0001).sum()),
                        "different": int((delta >= 0.0001).sum()),
                        "max": float(delta.max()) if len(delta) else None,
                        "archive": int(np.isfinite(held).sum()),
                        "current": int(np.isfinite(v).sum()),
                    }
            for band, (a, b) in BANDS.items():
                mask = pair(y) & ((h > a) & (h <= b))[:, None]
                n = mask.sum(0)
                stats = measures(fields, y, mask)
                for j in np.flatnonzero(n >= 24):
                    rms = vrow(stats, j, 0)
                    if cut != "nominal":
                        delay.append(
                            [
                                c,
                                cut,
                                band,
                                int(j),
                                eligible[j],
                                int(n[j]),
                                *[
                                    rms.get(k)
                                    for k in (
                                        "main",
                                        "fade",
                                        "signal",
                                        "recent",
                                        "exact",
                                        "point",
                                        "mean25",
                                    )
                                ],
                            ]
                        )
                        continue
                    ref = controls[c, names[j], band, "base"]
                    assert int(n[j]) == int(ref["n"])
                    compare(ref["raw"], rms["base"])
                    if "archive" in rms:
                        compare(ref["held"], rms["archive"])
                    else:
                        assert not ref["held"]
                    compare(
                        controls[c, names[j], band, "usual_fading"]["error"],
                        rms["fade"],
                    )
                    compare(
                        controls[c, names[j], band, "usual_steady"]["error"],
                        rms["steady"],
                    )
                    if ref["ramp"]:
                        rms["ramp"] = float(ref["ramp"])
                    row = {
                        "case": c,
                        "band": band,
                        "index": int(j),
                        "station": names[j],
                        "fit": eligible[j],
                        "n": int(n[j]),
                        "rms": rms,
                    }
                    if band == "whole":
                        row["bias"] = vrow(stats, j, 1)
                    if c in DEV:
                        prior = earlier[c, j, band]
                        assert prior["n"] == row["n"] and prior["station"] == names[j]
                        for label, arm in [
                            ("internal_head", "main"),
                            ("control_head", "flat"),
                            ("control", "half"),
                            ("internal", "interior"),
                        ]:
                            compare(prior["rms"][label], rms[arm])
                        if eligible[j]:
                            compare(prior["rms"]["tied"], rms["point"])
                        if "qual" in prior:
                            row.update(qual=prior["qual"], strict=prior["strict"])
                    results.append(row)
            if cut == "nominal":
                for d in range(14):
                    window = (h > 24 * d) & (h <= 24 * (d + 1))
                    valid = pair(y) & window[:, None]
                    stats = measures(fields, y, valid)
                    n = valid.sum(0)
                    support = (n >= 24) & np.isfinite(held)
                    for group, idx in {
                        "all": np.ones(43, bool),
                        "other": (np.arange(43) < 2) | (np.arange(43) >= 10),
                        "matched": np.isin(np.arange(43), [2, 3, 4, 5, 6, 8, 9]),
                        "port": np.arange(43) == 5,
                        "collinsville": np.arange(43) == 6,
                    }.items():
                        ok = support & idx
                        if not ok.any():
                            continue
                        scores = {
                            a: round(float(x[0][ok].mean()), 5)
                            for a, x in stats.items()
                            if pair(x[0][ok]).all()
                        }
                        daily.append(
                            {
                                "case": c,
                                "day": d + 1,
                                "group": group,
                                "sites": int(ok.sum()),
                                "readings": int(n[ok].sum()),
                                "hours": float(window.sum() / 4),
                                "rms": scores,
                            }
                        )
    assert len(results) * 3 == len(delay)
    save("transfer", {"rows": results, "holds": holdinfo})
    save(
        "cutoff",
        {
            "header": "case cut band index fit n main fade signal recent exact point mean25",
            "rows": delay,
        },
    )
    save("daybook", {"rows": daily})


if __name__ == "__main__":
    join()
