"""Survey class and support, with full-resolution LAS header validation."""

import sys
import numpy as np
from pyproj import Transformer
from scipy.stats import binned_statistic

from readers216 import ensure
from revision216 import limits
from sources216 import digest, report
from geometry216 import grid, relief, SHAPE

sys.path.insert(0, str(ensure()))
import laspy

HASH = {
    "w2185n2034": "ccc241a31d981db8896a31607c07f34f30a0b3ca5d077c216a6c61498f521b16",
    "w2185n2035": "48b84ecda9631ffeb7654368e593bf7b814ccc79f5c09d4bb9c7d67c1a4a02a3",
    "w2185n2036": "a53e7dfddc0c7ade19bee248bb3dc776eddfb9a8b586633da46807773c238aae",
}
to_grid = Transformer.from_crs(6350, 32610, always_xy=True)


def data():
    items, current, caps = limits()
    for name, r, p in items:
        assert digest(p) == HASH[name] and p.stat().st_size == current[name]["length"]
        with laspy.open(p, laz_backend=laspy.LazBackend.Lazrs) as file:
            h = file.header
            crs = h.parse_crs()
            assert [part.to_epsg() for part in crs.sub_crs_list] == [6350, 5703]
            assert all(v.unit_name == "meter" for v in crs.axis_info)
            assert (
                h.global_encoding.gps_time_type.value == 1 and str(h.version) == "1.4"
            )
            assert h.point_format.id == 6 and np.allclose(h.scales, [0.01] * 3)
            assert h.point_count < 1300000
            row = file.read()
            assert len(row) == h.point_count
            yield name, row


def point_groups():
    for name, p in data():
        u, v = to_grid.transform(np.asarray(p.x), np.asarray(p.y))
        f, g = (~grid) * (u, v)
        c = np.floor(f).astype(int)
        i = np.floor(g).astype(int)
        inside = (c >= 0) & (i >= 0) & (c < SHAPE[1]) & (i < SHAPE[0])
        ok = inside & ~np.asarray(p.withheld, bool)
        idx = i[ok] * SHAPE[1] + c[ok]
        detail = dict(
            total=len(c),
            inside=int(inside.sum()),
            withheld_inside=int((inside & ~ok).sum()),
        )
        yield (
            name,
            detail,
            idx,
            np.asarray(p.z)[ok],
            np.asarray(p.classification)[ok],
            np.asarray(p.gps_time)[ok],
            np.asarray(p.point_source_id)[ok],
        )


def assess():
    vals = list(point_groups())
    z = relief()["median"].ravel()
    plateau = np.rint(z * 100) == 389
    assert plateau.sum() == 30696
    k, a, cl = (np.concatenate([r[j] for r in vals]) for j in (2, 3, 4))
    out = dict(
        acquisition_caps=limits()[2],
        tiles={name: dict(details, sha256=HASH[name]) for name, details, *_ in vals},
        sections={},
        classes={"2": "ground", "9": "water", "17": "bridge", "20": "ignored ground"},
    )
    for section, act in [("plateau", plateau), ("control", ~plateau)]:
        entry = out["sections"][section] = dict(samples=int(act.sum()), returns={})
        for key in sorted(set([2, 9, 17, 20, *np.unique(cl)])):
            use = (cl == key) & act[k]
            dist = np.bincount(k[use], minlength=len(z))
            trusted = dist >= 2
            note = entry["returns"][str(key)] = dict(
                n=int(use.sum()),
                covered=int((dist > 0).sum()),
                repeated=int(trusted.sum()),
            )
            if key == 2 and trusted.any():
                med = binned_statistic(
                    k[use], a[use], bins=np.arange(z.size + 1), statistic="median"
                ).statistic
                error = med[trusted] - z[trusted]
                note.update(
                    median_abs_m=float(np.median(abs(error))),
                    signed5_50_95_m=np.percentile(error, [5, 50, 95]).tolist(),
                )
        assert sum(v["n"] for v in entry["returns"].values()) == act[k].sum()
    grounds = [row["returns"]["2"] for row in out["sections"].values()]
    out.update(
        ground_eligible=grounds[0]["repeated"] >= int(plateau.sum()) / 2
        and grounds[1].get("median_abs_m", 1) < 0.20
    )
    return out


if __name__ == "__main__":
    assert __debug__
    result = assess()
    print(result)
    report(result, "cloud")
