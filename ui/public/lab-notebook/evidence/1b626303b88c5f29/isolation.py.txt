"""Quantify attribution sensitivity without changing fitted methods or labels."""

import numpy as np
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from archives import BASE, TEST, emit, read, digest
from series import training, recent
from domain import classify
from geometry216 import features, grid, SHAPE, masks
from attribution import checks, robust
from spatial import survey, train, infer
from shapes import fit_cut, cutmaps
from banks216 import score
from flood import controls

NAMES = ("original", "switch_block", "shelf0_contact", "shelf50_contact", "static")


def mask():
    geo, _ = classify()
    assert geo["selected"] != 0
    links = [
        p
        for p in geo["polygons"]
        if p["label"] == "Sacramento River" and all(x["exact"] for x in p["links"])
    ]
    assert len(links) == 1
    _, data = features()
    _, region = masks()
    polygons = [
        transform_geom(4326, 32610, s["geometry"])
        for s in data["area"]
        if {k.lower(): v for k, v in s["properties"].items()}["permanent_identifier"]
        == links[0]["polygon"]
    ]
    assert len(polygons) == 1
    rival = rasterize(
        [(polygons[0], 1)],
        out_shape=SHAPE,
        transform=grid,
        all_touched=True,
        dtype="uint8",
    ).astype(bool)
    return robust(region["barrier"], (geo["r"], geo["c"]), rival, 3)


def local(trainset, tests, area, history):
    results = {}
    for period in sorted(set(k[:4] for k in tests)) if history else ["none"]:
        ref = {k: r for k, r in trainset.items() if k[:4] != period}
        model = train(ref, period)
        fit = fit_cut(ref, period)
        for day, row in tests.items():
            if history and day[:4] != period:
                continue
            h, q = row["stage"], row["discharge"]
            predictions = infer(model, h, q)
            predictions.update(cutmaps(fit, h))
            op = results[day] = dict(q=q, scores={})
            for name in ("qa", "spectral"):
                if name not in row:
                    continue
                ok, truth = row[name]
                pairs = {}
                for scope, select in [
                    ("whole", True),
                    ("local", area),
                    ("outer", ~area),
                ]:
                    pairs[scope] = {
                        k: score(ok & select, truth, predictions[k])[:5] for k in NAMES
                    }
                for key in NAMES:
                    assert np.array_equal(
                        pairs["whole"][key],
                        np.add(pairs["local"][key], pairs["outer"][key]),
                    )
                op["scores"][name] = dict(local=pairs["local"], whole=pairs["whole"])
    return results


def totals(records):
    output = {}
    for period in ("low", "moderate", "high", "all"):
        dates = [
            r
            for r in records.values()
            if period == "all"
            or (period == "low" and r["q"] < 50.0)
            or (period == "moderate" and 50 <= r["q"] <= 500.0)
            or (period == "high" and r["q"] > 100.0)
        ]
        if not dates:
            continue
        group = output[period] = {}
        for attr in ("qa", "spectral"):
            scores = [r["scores"][attr] for r in dates if attr in r["scores"]]
            if not scores:
                continue
            group[attr] = dict(n=len(scores))
            for region in ("whole", "local"):
                sums = {
                    key: np.asarray([s[region][key] for s in scores])
                    .sum(axis=0)
                    .tolist()
                    for key in NAMES
                }
                group[attr][region] = sums
    return output


def run():
    flags = checks()
    report = dict(
        controls=flags,
        source=digest(BASE / "domain.json"),
        columns=["valid", "wet", "false_wet", "missed", "wrong"],
    )
    try:
        area, variants = mask()
    except ValueError as exc:
        report.update(eligible=False, reason=str(exc))
        return report
    assert area.shape == survey()["core"].shape
    report.update(
        eligible=True, variants=variants, area=int(area.sum()), total=int(area.size)
    )
    earlier = training()
    for group, dataset in [
        ("development", earlier),
        ("later", recent(TEST, "standard")),
        ("stress", controls()),
    ]:
        records = local(earlier, dataset, area, group == "development")
        result = totals(records)
        report[group] = dict(totals=result, dates=records)
        for label in ("qa", "spectral"):
            measures = result["all"][label]["whole"]
            if group == "development":
                old = read(BASE / "continuity.json")["totals"]["all"][label]
                assert all(measures[k][4] == old[k] for k in NAMES)
            else:
                source = (
                    read(BASE / "verification.json")["clocks"]["standard"]["results"][
                        "0.0"
                    ]["groups"]["all"][label]
                    if group == "later"
                    else read(BASE / "flood.json")["runs"]["0.0"]["groups"]["all"][
                        label
                    ]["counts"]
                )
                assert all(measures[k] == source[k] for k in NAMES)
    return report


if __name__ == "__main__":
    out = run()
    print(out["eligible"], out.get("reason"), out.get("area"), out.get("variants"))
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
    emit(out, "isolation")
