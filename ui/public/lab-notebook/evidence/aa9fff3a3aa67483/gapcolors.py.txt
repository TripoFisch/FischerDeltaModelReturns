"""Competing path tests using the same pre-event aerial evidence in each season."""

import numpy as np
from pyproj import Transformer
from field_sources import HERE, sha, emit
from junction_views import sources, read_tile


def strip(image, pose, xy1, xy2, offset=0.0):
    direction = np.array(xy2) - np.array(xy1)
    length = np.linalg.norm(direction)
    if length < 5.0:
        raise ValueError("Short reference segment")
    normal = np.array([-direction[1], direction[0]]) / length
    n = int(np.ceil(length))
    axis = (np.arange(n) + 0.5) / n
    s = (
        xy1
        + axis[:, None, None] * direction
        + (np.arange(-2, 3)[:, None] + offset) * normal
    )
    xy = Transformer.from_crs(32610, 26910, always_xy=True).transform(
        s[:, :, 0], s[:, :, 1]
    )
    col, row = ~pose * xy
    i, j = np.floor(row).astype(int), np.floor(col).astype(int)
    assert (
        i.min() >= 0
        and j.min() >= 0
        and i.max() < image.shape[1]
        and j.max() < image.shape[2]
    )
    samples = image[:, i, j].astype(float)
    rgb = samples[:3].mean(axis=0)
    r, _, _, n = samples
    assert (r + n > 0).all()
    return np.stack(
        [np.median(rgb, axis=1), np.median((n - r) / (n + r), axis=1)], axis=1
    )


def agreement(a, b, v):
    if min(len(a), len(b)) < 10:
        raise ValueError("Approach is too short")
    matches = np.ones((len(v), 2), bool)
    for approach in (a, b):
        p, q = np.percentile(approach, [10, 90], axis=0)
        matches &= (v >= p) & (v <= q)
    return dict(
        n=len(v),
        joint=int(matches.all(axis=1).sum()),
        separate=matches.sum(axis=0).tolist(),
        fraction=float(matches.all(axis=1).mean()),
    )


def tests():
    liquid = np.tile([100.0, -0.2], (20, 1))
    dry = np.tile([80.0, 0.3], (20, 1))
    assert agreement(liquid, liquid, liquid)["fraction"] == 1.0
    assert (
        agreement(liquid, dry, dry)["fraction"]
        == agreement(liquid, liquid, dry)["fraction"]
        == 0.0
    )
    return dict(reference=True, rejection=True)


def run():
    years = {}
    for k, v, center, scene in sources():
        img, pose, receipt = read_tile(k, center, scene)
        earlier, later = (
            np.array(v.approach(side, 0.0).coords[0]) for side in [True, False]
        )
        a = strip(img, pose, np.array(v.approach(True, 20.0).coords[0]), earlier)
        b = strip(img, pose, later, np.array(v.approach(False, 20.0).coords[0]))
        arms = {
            str(offset): agreement(a, b, strip(img, pose, earlier, later, offset))
            for offset in (-20, 0, 20)
        }
        primary = arms["0"]["fraction"]
        ok = primary >= 0.6 and all(
            arms[w]["fraction"] < primary for w in ("-20", "20")
        )
        years.setdefault(str(k), {})[str(receipt["year"])] = dict(
            source=receipt, ratings=arms, qualifies=ok
        )
    accepted = {
        k: sum(v["qualifies"] for v in stories.values()) for k, stories in years.items()
    }
    return dict(
        accepted=accepted,
        all_supported=all(v >= 2 for v in accepted.values()),
        checks=tests(),
        source=sha(HERE / "jumps.json"),
        years=years,
    )


if __name__ == "__main__":
    r = run()
    print(r["accepted"])
    for k, s in r["years"].items():
        print(k, [(yr, v["ratings"]["0"]["fraction"]) for yr, v in s.items()])
    emit(r, "junction")
