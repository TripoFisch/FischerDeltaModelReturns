"""Test a different interpretation of the same Landsat grids on common support."""

from pathlib import Path
import sys

import numpy as np
import rasterio
from scipy.ndimage import distance_transform_edt

from balance216 import operators
from transfer216 import geometry_only, pixels
from margin import BOX_ALL
from district import landsat
from compare import HERE, imagery, report, sha, tr
from fields import read

PRIOR = HERE.parent / "delta_flood_front_20261230"
APRIL = ("1986-04-06", "1986-04-22")


def visible(day, u, v, dry):
    src = read(PRIOR / "optics.json")["receipts"][day]
    name = src["item"]
    a = imagery.root / (name + ".tif")
    b = imagery.root / (name + "_cloud_qa.tif")
    assert sha(a) == src["qa_sha256"] and sha(b) == src["sha256"]
    with rasterio.open(a) as qa, rasterio.open(b) as alt:
        assert qa.crs == alt.crs and qa.transform == alt.transform
        lon, lat, q = imagery.read_pixels(qa)
        lon2, lat2, w = imagery.read_pixels(alt)
        assert np.array_equal(lon, lon2) and np.array_equal(lat, lat2)
    x, y = tr.transform(lon, lat)
    i = np.rint((y[0, 0] - v) / 30).astype(int)
    j = np.rint((u - x[0, 0]) / 30).astype(int)
    good = (i >= 0) & (j >= 0) & (i < q.shape[0]) & (j < q.shape[1])
    i = i.clip(0, q.shape[0] - 1)
    j = j.clip(0, q.shape[1] - 1)
    assert np.max(np.hypot(x[i, j] - u, y[i, j] - v)[good]) < 0.01
    common = ((q & 59) == 0) & ((w & 30) == 0)
    buffered = distance_transform_edt(np.pad(common, 1))[1:-1, 1:-1] > 2
    fields = dict(qa=(q & 128) != 0, ledaps=(w & 32) != 0)
    source = dict(qa=sha(a), ledaps=sha(b))
    pairs = dict(pair=np.ones_like(common, bool))
    if day == APRIL[0]:
        cache = Path(sys.argv[2]).parent / "floodfront"
        data = {}
        for band, expected in [
            (
                "green",
                "2f1e9dbb87e3071258e52a1670a5b909593a7815ff553202af604b27d159d114",
            ),
            (
                "swir16",
                "31208f7d5880ab4cd60107ac6d1edc883f08b947b2b5262c34d27f9fd35ff4fa",
            ),
        ]:
            path = cache / (day + "-" + band + ".npy")
            assert sha(path) == expected
            source[band] = expected
            arr = np.load(path, allow_pickle=False)
            assert arr.shape == q.shape
            data[band] = arr.astype(float) * 0.0000275 - 0.2
        g, s = data["green"], data["swir16"]
        pairs["triple"] = (g >= 0) & (s >= 0) & (g <= 1) & (s <= 1) & (g + s > 0)
        fields["spectral"] = g > s
    options = {}
    for tag, support in pairs.items():
        values = {
            key: m[i, j]
            for key, m in fields.items()
            if key != "spectral" or tag == "triple"
        }
        agree = np.all(np.stack(list(values.values())) == values["qa"], axis=0)
        for label, ok in [("clear", common), ("buffer", buffered)]:
            selected = good & dry & ok[i, j] & support[i, j]
            options[tag + "_" + label] = (selected, agree, values)
    return options, source


def run():
    district, profiles, _ = geometry_only()
    u, v, use, fold, groups = pixels(district)
    earlier = read(HERE.parent / "new_hope_events_20261230/baseline.json")
    rows = {r["acquisition"][:10]: r for r in earlier["earlier"]}
    dry = np.ones_like(fold, bool)
    for day in ("1985-09-26", "1985-11-06"):
        clear, wet = landsat(day, rows[day], BOX_ALL)
        dry &= clear[use] & ~wet[use]
    model = read(HERE / "balanced.json")
    observe = operators(u, v)
    output = {
        "sources": {},
        "days": {},
        "forecast_sha256": sha(HERE / "balanced.json"),
        "missing": {
            "1986-04-22": ["green", "swir16"],
            "1986-05-08": ["green", "swir16", "ledaps"],
        },
    }
    for day in APRIL:
        options, source = visible(day, u, v, dry)
        output["sources"][day] = source
        report_day = output["days"][day] = {}
        for mode in ("jones", "volume"):
            predicted = {}
            for phase in (0, 1):
                steps = [
                    s
                    for s in model["steps"]
                    if (s["training"], s["target"], s["rate"]) == (phase, day, mode)
                ]
                assert len(steps) == 1
                for name in ("base", "mapped"):
                    h = steps[0]["models"][name]["h"]
                    vote = observe(profiles[name], h)[0]["vote"] > 0.5
                    predicted.setdefault(name, np.zeros_like(fold, bool))[
                        fold != phase
                    ] = vote[fold != phase]
            a, b = predicted["base"], predicted["mapped"]
            changes = a != b
            trial = report_day[mode] = {}
            for support, (valid, agree, maps) in options.items():
                detail = trial[support] = {}
                for key, mask in groups.items():
                    known = valid & mask
                    n = int(known.sum())
                    record = detail[key] = dict(
                        count=n,
                        conflict=int((known & ~agree).sum()),
                        changed=int((known & changes).sum()),
                        disputed_change=int((known & changes & ~agree).sum()),
                    )
                    for label, truth in dict(maps, unanimous=maps["qa"]).items():
                        m = known & agree if label == "unanimous" else known
                        total = int(m.sum())
                        base = int(np.sum(m & (a != truth)))
                        candidate = int(np.sum(m & (b != truth)))
                        fixes = int(np.sum(m & changes & (b == truth)))
                        harms = int(np.sum(m & changes & (a == truth)))
                        assert base - candidate == fixes - harms
                        record[label] = dict(
                            n=total,
                            base=base,
                            mapped=candidate,
                            fixed=fixes,
                            harmed=harms,
                        )
    return output


if __name__ == "__main__":
    assert __debug__
    result = run()
    report(result, HERE / "flags.json")
    for day, values in result["days"].items():
        for mode, groups in values.items():
            for kind, rows in groups.items():
                a = rows["total"]
                print(
                    day,
                    mode,
                    kind,
                    a["count"],
                    a["changed"],
                    a["disputed_change"],
                    {
                        k: v["mapped"] - v["base"]
                        for k, v in a.items()
                        if isinstance(v, dict)
                    },
                )
