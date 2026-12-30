"""Bound the value of a local downstream level difference without fitting head."""

from pathlib import Path
import json
import sys

import numpy as np
from scipy.ndimage import label

HERE = Path(__file__).resolve().parent
EARLIER = HERE.parent / "hope216_margin_20261230"
sys.path.insert(0, str(EARLIER))
from sources216 import read, digest
from banks216 import inputs, score, majority
from geometry216 import geometry, relief, masks
from viaduct216 import locate, projected


def check():
    pin = read(EARLIER / "checks.json")
    for names in ("scripts", "plans", "results"):
        for name, expected in pin[names].items():
            assert digest(EARLIER / name) == expected
    x = read(EARLIER / "corridor.json")
    assert not x["qualified"]
    center = x["paired"]["3719"]["water"]["200"]["0.0"]
    assert center["n"] == 26 and abs(center["p10_50_90"][1] - 0.45) < 1.0e-8
    return 0.45


def geography():
    x, y = projected()
    _, lines = locate()
    north = 0.5 * (lines["8-E Main St"] + lines["9-Sierra RR"])
    known = np.isfinite(north)
    side = (y[:, None] < north) & known
    at = np.argmin(abs(x))
    assert known[at] and (north[at] < 0) and not np.any(side[:, ~known])
    return side, dict(
        station_north_of_crossing_m=float(-north[at]),
        known_columns=int(known.sum()),
        untested_columns=int((~known).sum()),
        downstream_samples=int(side.sum()),
    )


def predict(z, m, shift, dates):
    # Equivalent for access only. A local head H - d exceeds z exactly when
    # H exceeds z + d. No height is written to the survey or used for volume.
    surface, source, _ = geometry(z + shift, m)
    result = {}
    for day, r in dates.items():
        h = r["stage"]
        wet = surface < h
        allowed = (z + shift < h) & ~m["barrier"]
        ids, n = label(allowed)
        supported = np.zeros(n + 1, dtype=bool)
        supported[ids[source]] = True
        supported[0] = False
        assert np.array_equal(wet, supported[ids]) and not np.any(wet & m["barrier"])
        result[day] = majority(wet)
    return result


def run():
    h = check()
    side, info = geography()
    z = relief()["median"]
    _, m = masks()
    records = inputs()
    base = read(EARLIER / "transfer.json")
    out = dict(
        origin=digest(EARLIER / "checks.json"),
        methods=digest(Path(__file__)),
        registration=digest(HERE / "headloss.md"),
        geometry=info,
        columns=[
            "valid",
            "wet",
            "false_wet",
            "false_dry",
            "wrong",
            "changed",
            "corrected",
            "introduced",
            "optimistic_floor",
        ],
        days={},
        groups={},
        passing=[],
    )
    ref = predict(z, m, np.zeros_like(z), records)
    variants = {
        key: predict(z, m, delta, records)
        for key, delta in (
            ("all", h * side),
            ("small", 0.12 * side),
            ("reverse", -h * side),
            ("uniform", np.full_like(z, h)),
        )
    }
    variants["flood"] = {
        day: (variants["all"][day] if row["discharge"] > 100.0 else ref[day])
        for day, row in records.items()
    }
    variants["static"] = {day: majority(m["area"]) for day in records}
    variants["original"] = ref
    for day, r in records.items():
        group = out["days"][day] = dict(
            flow_m3s=r["discharge"], station_m=r["stage"], labels={}
        )
        assert not np.any(variants["all"][day] & ~variants["small"][day])
        assert not np.any(variants["small"][day] & ~ref[day])
        assert not np.any(ref[day] & ~variants["reverse"][day])
        for sensor in ("qa", "spectral"):
            summaries = group["labels"][sensor] = {}
            mask, y = r[sensor]
            obs = base["days"][day]["stated"][sensor]
            for arm, trial in variants.items():
                pred = trial[day]
                wrong = score(mask, y, pred)[:5]
                if arm in ("original", "static"):
                    assert (
                        wrong == obs["connected" if arm == "original" else "static"][:5]
                    )
                flip = (pred != ref[day]) & mask
                reduced = int((flip & (pred == y)).sum())
                added = int((flip & (pred != y)).sum())
                before = obs["connected"][4]
                assert wrong[4] == before - reduced + added
                summaries[arm] = wrong + [
                    int(flip.sum()),
                    reduced,
                    added,
                    before - reduced,
                ]
    for period in ("2017", "2019", "2023", "high", "low", "all"):
        when = [
            k
            for k, r in records.items()
            if period == "all"
            or k.startswith(period)
            or (period == "high" and r["discharge"] > 100.0)
            or (period == "low" and r["discharge"] <= 100.0)
        ]
        section = out["groups"][period] = {"dates": when}
        for sensor in ("qa", "spectral"):
            section[sensor] = {
                arm: np.sum(
                    [out["days"][d]["labels"][sensor][arm] for d in when], axis=0
                ).tolist()
                for arm in variants
            }
    for arm in ("flood", "all", "reverse", "small", "uniform"):
        supported = True
        for period in ("2017", "2019", "2023", "high"):
            for sensor in ("qa", "spectral"):
                table = out["groups"][period][sensor]
                base_error = min(table[x][4] for x in ("original", "static"))
                proposed = table[arm][4]
                supported &= (
                    proposed < base_error
                    if period in ("2017", "2023")
                    else proposed <= base_error
                )
        if supported:
            out["passing"].append(arm)
    return out


if __name__ == "__main__":
    assert __debug__ and len(sys.argv) == 3
    data = run()
    print(data["geometry"], data["passing"])
    for group, row in data["groups"].items():
        print(group, len(row["dates"]), {k: r[4:] for k, r in row["qa"].items()})
        print("spectral", {k: r[4] for k, r in row["spectral"].items()})
    content = json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n"
    target = HERE / "bounds.json"
    if target.exists():
        assert target.read_text() == content
    else:
        with target.open("x") as f:
            f.write(content)
