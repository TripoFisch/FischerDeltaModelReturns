"""Attribute evidence by independently identified reach, leaving gauge veto intact."""

import numpy as np
from scipy.ndimage import binary_dilation, label
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from archives import BASE, TEST, emit, read, digest
from series import training, recent
from domain import classify
from geometry216 import features, grid, SHAPE, masks
from attribution import coarsen
from isolation import local, totals, NAMES
from flood import controls


def select(barriers, anchor, source, rival, scale):
    if any(
        m.shape != barriers.shape or m.dtype != bool or not m.any()
        for m in (barriers, rival, source)
    ):
        raise ValueError("Expected nonempty aligned maps")
    r, c = anchor
    if not 0 < r < barriers.shape[0] - 1 or not 0 < c < barriers.shape[1] - 1:
        raise ValueError("Station neighborhood cropped")
    active = np.ones_like(source)
    records = []
    square = np.ones((3, 3), bool)
    for n in (0, 1, 2):
        stop = barriers if not n else binary_dilation(barriers, square, iterations=n)
        for wide in (False, True):
            regions, count = label(~stop, square if wide else None)
            uncovered = source & ~stop
            pieces = np.unique(regions[uncovered])
            single = len(pieces) == 1
            component = np.isin(regions, pieces)
            around = regions[r - 1 : r + 2, c - 1 : c + 2]
            compatible = bool(stop[r, c] or component[r, c])
            coverage = float(uncovered.sum() / source.sum())
            other = bool((component & rival).any())
            ok = single and compatible and not other and coverage >= 0.5
            records.append(
                dict(
                    margin=n,
                    diagonal=wide,
                    remaining=coverage,
                    segments=len(pieces),
                    blocked=bool(stop[r, c]),
                    station=int(regions[r, c]),
                    nearby=around.tolist(),
                    separated=not other,
                    supported=ok,
                    count=int(component.sum()),
                )
            )
            active &= component
    mask = coarsen(active, scale)
    return (
        mask if mask.any() and all(x["supported"] for x in records) else None
    ), records


def mask():
    stop = np.zeros((20, 28), bool)
    stop[:, 17] = True
    reach = np.zeros_like(stop)
    reach[:, 6] = True
    other = np.zeros_like(stop)
    other[:, 21] = True
    assert select(stop, (6, 6), reach, other, 2)[0] is not None
    broken = stop.copy()
    broken[0, 17] = False
    assert select(broken, (6, 6), reach, other, 2)[0] is None
    broken = stop.copy()
    broken[10] = True
    assert select(broken, (6, 6), reach, other, 2)[0] is None
    geom, _ = classify()
    _, data = features()
    _, site = masks()
    anchors = []
    for name in ("Tule Canal", "Sacramento River"):
        links = [
            p
            for p in geom["polygons"]
            if p["label"] == name and all(x["exact"] for x in p["links"])
        ]
        assert len(links) == 1
        shapes = [
            transform_geom(4326, 32610, s["geometry"])
            for s in data["area"]
            if {k.lower(): v for k, v in s["properties"].items()}[
                "permanent_identifier"
            ]
            == links[0]["polygon"]
        ]
        assert len(shapes) == 1
        anchors.append(
            rasterize(
                [(shapes[0], 1)],
                out_shape=SHAPE,
                transform=grid,
                all_touched=True,
                dtype="uint8",
            ).astype(bool)
        )
    return select(site["barrier"], (geom["r"], geom["c"]), *anchors, 3)


def run():
    assert not read(BASE / "isolation.json")["eligible"]
    footprint, records = mask()
    result = dict(
        prior=digest(BASE / "isolation.json"),
        defenses=["broken_divide", "split_source"],
        variants=records,
        usable=footprint is not None,
        columns=["valid", "wet", "false_wet", "missed", "wrong"],
    )
    if footprint is None:
        return result
    result["area"] = int(footprint.sum())
    data = training()
    for name, rows in [
        ("development", data),
        ("later", recent(TEST, "standard")),
        ("stress", controls()),
    ]:
        dates = local(data, rows, footprint, name == "development")
        summary = totals(dates)
        result[name] = dict(totals=summary, dates=dates)
        for op in ("qa", "spectral"):
            values = summary["all"][op]["whole"]
            if name == "development":
                prior = read(BASE / "continuity.json")["totals"]["all"][op]
                assert all(values[k][4] == prior[k] for k in NAMES)
            else:
                check = (
                    read(BASE / "verification.json")["clocks"]["standard"]["results"][
                        "0.0"
                    ]["groups"]["all"][op]
                    if name == "later"
                    else read(BASE / "flood.json")["runs"]["0.0"]["groups"]["all"][op][
                        "counts"
                    ]
                )
                assert all(values[k] == check[k] for k in NAMES)
    return result


if __name__ == "__main__":
    out = run()
    print(out["usable"], out.get("area"), out["variants"])
    for study in ("development", "later", "stress"):
        if study not in out:
            continue
        for k, r in out[study]["totals"].items():
            print(
                study,
                k,
                r["qa"]["local"]["original"][:2],
                {name: [q["local"][name][4] for q in r.values()] for name in NAMES},
            )
    emit(out, "reach")
