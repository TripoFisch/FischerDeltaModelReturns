"""Lower bounds from homogeneous shelf pixels and independent terrain classes."""

from pathlib import Path
import json

import numpy as np
from scipy.ndimage import distance_transform_edt

from sensitivity import HERE, EARLIER, geography, check
from sources216 import read, digest
from geometry216 import masks, relief, geometry
from viaduct216 import projected, locate
from banks216 import inputs, majority, score, fields


def partitions():
    side = geography()[0]
    _, lines = locate()
    centre = 0.5 * (lines["8-E Main St"] + lines["9-Sierra RR"])
    x, y = projected()
    known = fields(np.broadcast_to(np.isfinite(centre), side.shape)).all(axis=(1, 3))
    z = relief()["median"]
    _, m = masks()
    height = geometry(z, m)[0]
    plateau = fields(abs(height - 3.89) < 0.001).all(axis=(1, 3))
    contained = fields(side).sum(axis=(1, 3))
    certain = plateau & known & ((contained == 9) | (contained == 0))
    halves = majority(side).astype(int)
    marsh = np.where(majority(m["surface"]), 2, majority(m["marsh"]).astype(int))
    distance = 10.0 * distance_transform_edt(~m["tule"])[1::3, 1::3]
    bands = np.searchsorted([100.0, 300.0], distance)
    i, j = np.indices(halves.shape)
    blocks = 10 * (i // 10) + (j // 10)
    groups = {
        "shelf": np.zeros_like(halves),
        "sides": halves,
        "land": 3 * halves + marsh,
        "distance": 3 * halves + bands,
        "combined": 9 * halves + 3 * marsh + bands,
        "block": blocks,
    }
    assert np.array_equal(halves, (y[1::3, None] < centre[1::3]).astype(int))
    return (
        {key: np.where(certain, value, -1) for key, value in groups.items()},
        height,
        majority(m["area"]),
    )


def learn(training, group):
    # Fraction errors give each observed scene a single vote within its class.
    h = np.array([training[k]["stage"] for k in sorted(training)])
    candidates = np.unique(h)
    choices = np.unique(
        np.r_[
            3.89, h.min() - 0.01, h.max() + 0.01, (candidates[1:] + candidates[:-1]) / 2
        ]
    )
    choices = choices[np.argsort(abs(choices - 3.89), kind="stable")]
    active = choices[:, None] < h
    result = np.full(group.shape, 3.89)
    ok, water = (
        np.stack(x) for x in zip(*(training[k]["qa"] for k in sorted(training)))
    )
    for k in np.unique(group[group >= 0]):
        mask = group == k
        n = ok[:, mask].sum(axis=1)
        wet = (ok[:, mask] & water[:, mask]).sum(axis=1)
        loss = np.where(active, n - wet, wet) / np.maximum(n, 1)
        result[mask] = choices[loss.sum(axis=1).argmin()]
    return result


def bound(group, view, truth):
    ids = group[view & (group >= 0)]
    flags = truth[view & (group >= 0)]
    total = np.bincount(ids)
    moist = np.bincount(ids, weights=flags, minlength=len(total))
    assert np.all(moist <= total)
    return int(np.minimum(moist, total - moist).sum())


def run():
    check()
    data = inputs()
    batches, level, static = partitions()
    base = read(EARLIER / "transfer.json")
    core = batches["shelf"] >= 0
    baseline = level[1::3, 1::3]
    assert core.sum() > 0
    out = dict(
        source=digest(EARLIER / "checks.json"),
        algorithm=digest(Path(__file__)),
        locator=digest(HERE / "sensitivity.py"),
        registration=digest(HERE / "shelf.md"),
        footprint_n=int(core.sum()),
        groups={k: len(np.unique(v[core])) for k, v in batches.items()},
        columns=[
            "visible",
            "shelf_visible",
            "shelf_errors",
            "outside_errors",
            "oracle_inside",
            "oracle_plus_original_outside",
            "trained_errors",
            "original_errors",
            "static_errors",
        ],
        dates={},
        totals={},
        accepted=[],
    )
    for year in ("2017", "2019", "2023"):
        train = {k: v for k, v in data.items() if k[:4] != year}
        assert all(not k.startswith(year) for k in train)
        if year == "2023":
            assert max(train) < "2023"
        fields_by_group = {k: learn(train, v) for k, v in batches.items()}
        for day, r in data.items():
            if not day.startswith(year):
                continue
            observation = out["dates"][day] = {}
            original = majority(level < r["stage"])
            assert not np.any(core & ((baseline < r["stage"]) != original))
            for mode in ("qa", "spectral"):
                scores = observation[mode] = {}
                view, measured = r[mode]
                off = ~core & view
                inside = core & view
                misses = measured != original
                outside = int((off & misses).sum())
                inner = int((inside & misses).sum())
                nominal = base["days"][day]["stated"][mode]
                assert outside + inner == nominal["connected"][4]
                assert int((view & (static != measured)).sum()) == nominal["static"][4]
                for name, code in batches.items():
                    minimum = bound(code, view, measured)
                    guess = np.where(core, fields_by_group[name] < r["stage"], original)
                    wrong = score(view, measured, guess)[4]
                    assert minimum <= inner and wrong >= minimum + outside
                    scores[name] = [
                        int(view.sum()),
                        int(inside.sum()),
                        inner,
                        outside,
                        minimum,
                        minimum + outside,
                        wrong,
                        inner + outside,
                        nominal["static"][4],
                    ]
                assert (
                    scores["combined"][4]
                    <= min(scores["distance"][4], scores["land"][4])
                    <= scores["sides"][4]
                    <= scores["shelf"][4]
                )
    for group in ("2017", "2019", "2023", "high", "low", "all"):
        dates = [
            k
            for k, r in data.items()
            if group == "all"
            or k.startswith(group)
            or (group == "high" and r["discharge"] > 100)
            or (group == "low" and r["discharge"] <= 100)
        ]
        out["totals"][group] = {
            label: {
                name: np.sum(
                    [out["dates"][k][label][name] for k in dates], axis=0
                ).tolist()
                for name in batches
            }
            for label in ("qa", "spectral")
        }
    for name in ("land", "distance", "combined", "block"):
        passed = True
        for period in ("2017", "2023", "high"):
            for key, m in out["totals"][period].items():
                t = m[name]
                passed &= (
                    t[6] <= t[7]
                    if period == "high"
                    else t[6] < min(t[7], t[8], m["sides"][6])
                )
        if passed:
            out["accepted"].append(name)
    return out


if __name__ == "__main__":
    assert __debug__
    out = run()
    print(out["groups"], out["footprint_n"], out["accepted"])
    for key, v in out["totals"].items():
        print(key, v["qa"]["sides"], {k: r[4:7] for k, r in v["qa"].items()})
        print("spectral", v["spectral"]["sides"], v["spectral"]["combined"])
    s = json.dumps(out, sort_keys=True, indent=2, allow_nan=False) + "\n"
    p = HERE / "shelf.json"
    if p.exists():
        assert p.read_text() == s
    else:
        with p.open("x") as f:
            f.write(s)
