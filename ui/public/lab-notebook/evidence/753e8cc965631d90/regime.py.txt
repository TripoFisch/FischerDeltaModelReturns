"""Static ordinal wetland regime labels, external to the surface observations."""

import json
import sys
from pathlib import Path

import numpy as np
from basis import frame, measure, totals
from mapped import shift
from memory import order, painting
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from score import save

REGIME = {"A": 1, "C": 2, "F": 3, "H": 4, "K": 0}


def wetland(cache, z, tr, touched=True):
    data = json.loads((cache / "wetlands.json").read_bytes())["features"]
    potential = np.zeros_like(z)
    original = np.zeros_like(z)
    wet = np.zeros_like(z)
    for feature in data:
        code = feature["properties"]["ATTRIBUTE"]
        indicator = code.rstrip("x")[-1]
        assert indicator in REGIME
        value = REGIME[indicator]
        geom = transform_geom(4326, 32610, feature["geometry"])
        cells = rasterize(
            [(geom, 1)],
            out_shape=z.shape,
            transform=tr,
            all_touched=touched,
            dtype="uint8",
        ).astype(bool)
        potential[cells] = np.maximum(value, potential[cells])
        if not code.endswith("x"):
            original[cells] = np.maximum(value, original[cells])
        wet[cells] = 1
    return {
        "regime": potential,
        "exclude": original,
        "equal": wet,
        "west": shift(potential, -10),
        "east": shift(potential, 10),
    }


def rollout(source, target, cache, out):
    base, z, obs, folders, tr = frame(source, target)
    rows = {}
    classes = {}
    from transfer import ground

    spill = ground(source)[1]["spill"]
    for rule in (True, False):
        grids = wetland(cache, z, tr, rule)
        name = "touch" if rule else "centre"
        classes[name] = {
            k: [int((b == j).sum()) for j in range(5)] for k, b in grids.items()
        }
        for use in ("estimated", "known"):
            scores = {}
            for day, r in base["65"].items():
                f = folders[day[:4]]
                obs7 = obs[day]
                pct = (
                    r["fractions"]["q0"]
                    if use == "estimated"
                    else r["groups"]["all"]["water"] / r["groups"]["all"]["n"]
                )
                ranks = {k: order(-b, z) for k, b in grids.items()}
                ranks["ground"] = order(z, z)
                ranks["spill"] = spill
                ranks["history"] = order(-f, z)
                ranks["break"] = order(-f, ranks["regime"])
                plateau = np.rint(z * 100) == 389
                relief = order(z, z)
                places = np.flatnonzero(plateau)
                temporary = relief.copy()
                sequence = places[np.argsort(ranks["regime"].ravel()[places])]
                temporary.ravel()[sequence] = np.sort(relief.ravel()[places])
                ranks["plateau"] = temporary
                for v in ranks.values():
                    assert np.array_equal(np.sort(v.ravel()), np.arange(z.size))
                scores[day] = {
                    k: measure(painting(rank, pct), obs7) for k, rank in ranks.items()
                }
                if use == "estimated":
                    for a, b in [
                        ("ground", "bed"),
                        ("history", "history"),
                        ("spill", "spill"),
                    ]:
                        assert (
                            scores[day][a]["all"]
                            == r["groups"]["all"]["counts"]["q0-" + b]
                        )
            rows[name + "-" + use] = {"metrics": totals(base, scores), "dates": scores}
    save(out, "duration.json", {"classes": classes, "tests": rows})


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    rollout(*map(Path, sys.argv[1:]))
