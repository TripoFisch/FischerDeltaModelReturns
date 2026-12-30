"""Spatial and elevation support for water missed on observed flood recession."""

from scipy.ndimage import label, binary_dilation
from rasterio.transform import Affine
from pyproj import Transformer
import numpy as np
from inputs import HERE, emit, digest, read
from retention import context
from channel_grid import phase
from geometry216 import ROOT, SURVEY, masks, relief
from pixels import SHAPE, POSE


def sample():
    f = ROOT / "flooddrainage" / "bare.npz"
    assert digest(f) == read(SURVEY)["sha256"][f.name]
    with np.load(f, allow_pickle=False) as row:
        tr = Affine(*row["affine"][:6])
        epsg = int(row["epsg"])
        z = row["z"].astype(float)
    assert epsg == 26910 and tr.a == 1 and tr.e == -1
    coord = Transformer.from_crs(32610, epsg, always_xy=True)

    def pos(i, j):
        x, y = ~tr * coord.transform(*POSE * (j, i))
        return round(y), round(x)

    i0, j0 = pos(0, 0)
    n, m = SHAPE
    i1, j1 = pos(n, m)
    assert (
        (i1 - i0, j1 - j0) == (10 * n, 10 * m)
        and i0 >= 0
        and j0 >= 0
        and i1 <= len(z)
        and j1 <= z.shape[1]
    )
    local = z[i0:i1, j0:j1].reshape(n, 10, m, 10)
    floor = local.min(axis=(1, 3))
    median = np.median(local, axis=(1, 3))
    assert np.isfinite(floor).all() and (floor <= median).all()
    legacy = relief()["median"]
    assert np.array_equal(
        z[i0 + 5 : i1 + 5, j0 - 5 : j1 - 5].reshape(n, 10, m, 10).min(axis=(1, 3)),
        relief()["minimum"],
    )
    return dict(median=median, floor=floor, legacy=legacy)


def longest(mask):
    # Require both sides to be observed. No image edges or cloud gaps.
    hits = 0
    for r in np.asarray(mask, dtype=int):
        v = np.diff(np.r_[0, r, 0])
        lengths = np.flatnonzero(v < 0) - np.flatnonzero(v > 0)
        hits = max(hits, max(lengths, default=0))
    return int(hits)


def straight(wet, dry):
    if np.any(wet & dry):
        raise ValueError("Conflicting observations")
    result = []
    for a, b in [(wet, dry), (wet.T, dry.T)]:
        result.extend((longest(a[1:] & b[:-1]), longest(a[:-1] & b[1:])))
    return 10 * max(result)


def check():
    a = np.zeros((20, 20), bool)
    a[:4, :13] = True
    assert straight(a, ~a) == straight(~a, a) == straight(a.T, ~a.T) == 130
    b = ~a
    b[:, 5] = False
    assert straight(a, b) == 70
    assert straight(a, np.zeros_like(a)) == 0
    return dict(reverse=True, invalid_gap=True, unpaired=True)


def groups(mask, known_dry, channel, eight=False):
    structure = np.ones((3, 3), bool) if eight else None
    ids, n = label(mask, structure)
    widths = np.bincount(ids.ravel(), minlength=n + 1)
    assert widths[1:].sum() == mask.sum()
    patches = []
    for k in np.flatnonzero(widths >= 100):
        if k == 0:
            continue
        patch = ids == k
        patches.append(
            dict(
                samples=int(widths[k]),
                straight_m=straight(patch, known_dry),
                touches_channel=bool(
                    (binary_dilation(patch, structure) & channel).any()
                ),
            )
        )
    return dict(
        count=n,
        max_samples=int(max(widths[1:], default=0)),
        hectare=sorted(patches, key=lambda p: -p["samples"]),
    )


def run():
    z = sample()
    _, m = masks()
    open_water = phase(m["surface"]) > 2
    marsh = (phase(m["marsh"]) > 2) & ~open_water
    channel = phase(m["tule"]) > 0
    mapped = dict(water=open_water, marsh=marsh, other=~(open_water | marsh))
    history = read(HERE / "retention.json")["dates"]
    days = {}
    archive = {}
    for d, row, now, areas in context():
        h = row["stage"]
        valid, wet = row["labels"]["green_nir"]
        paired = valid & areas["reach"]
        dry = paired & ~wet
        prior = history[d]["prior"]
        active = history[d]["eligible"]
        missing = paired & wet & ~now
        assert missing.sum() == history[d]["reach_green_nir"]["now"][3]
        groups0 = {
            "missed": missing,
            "secure": missing & row["agreement"],
            "visible": paired & wet,
        }
        if prior:
            earlier, previously_wet = archive[prior]
            for k, v in [
                ("new", earlier & ~previously_wet),
                ("repeated", earlier & previously_wet),
                ("unknown", ~earlier),
            ]:
                groups0[k] = missing & v
            assert (
                sum(groups0[k].sum() for k in ["new", "repeated", "unknown"])
                == missing.sum()
            )
        archive[d] = (paired, wet)
        info = days[d] = dict(
            stage=h,
            previous=prior,
            recession=active,
            groups={},
            terrain_clear_wet=int((paired & (z["median"] < h)).sum()),
        )
        for name, region in groups0.items():
            unit = info["groups"][name] = dict(
                count=int(region.sum()),
                mapped={k: int((v & region).sum()) for k, v in mapped.items()},
            )
            assert sum(unit["mapped"].values()) == region.sum()
            for model, heights in z.items():
                unit[model] = [
                    int((region & (heights > h + u)).sum()) for u in (0.0, 0.12, 0.50)
                ]
                assert unit[model] == sorted(unit[model], reverse=True)
            if name == "missed":
                unit["four"] = groups(region, dry, channel)
                unit["eight"] = groups(region, dry, channel, True)
                assert unit["eight"]["count"] <= unit["four"]["count"]
        if missing.any():
            info["height_m"] = np.quantile(
                z["median"][missing] - h, [0.1, 0.5, 0.9]
            ).tolist()
    assert len(days) == 26
    return dict(
        checks=check(),
        source=digest(HERE / "retention.json"),
        bands_m=[0, 0.12, 0.50],
        dates=days,
    )


if __name__ == "__main__":
    outcome = run()
    for era in ("first", "later"):
        rows = [
            r["groups"]["missed"]
            for d, r in outcome["dates"].items()
            if (d[:4] < "2020") == (era == "first")
        ]
        print(era, sum(r["count"] for r in rows))
        for key in ("median", "legacy", "floor"):
            print(key, np.sum([r[key] for r in rows], axis=0))
        print(
            "mapped", {k: sum(r["mapped"][k] for r in rows) for k in rows[0]["mapped"]}
        )
    for d, s in outcome["dates"].items():
        r = s["groups"]["missed"]
        if r["count"] > 500:
            print(
                d,
                r["count"],
                s["groups"]["secure"]["count"],
                r["mapped"],
                r["median"],
                r["floor"],
                np.round(s["height_m"], 2),
                r["four"]["hectare"][:2],
                r["eight"]["max_samples"],
            )
    emit(outcome, "footprint")
