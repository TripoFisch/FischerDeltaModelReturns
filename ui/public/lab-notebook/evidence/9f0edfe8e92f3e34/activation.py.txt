"""Separate visibility from hydraulic contact without inventing visible channel cells."""

import numpy as np
from inputs import HERE, read, digest, emit
from pixels import cases
from placement import eval_scene, summarize, compare
from channel_grid import Placement
from regularity import Network, Surface, checks
from fringe_core import reach
from spatial import upper
from measure import KEYS

BASES = ("terrain", "static", "reference", "contact", "combined")


def train(place, rows, omit):
    assert len(rows) >= 4 and all(d[:4] < "2020" and d[:4] != omit for d in rows)
    h = np.array([r["stage"] for r in rows.values()])
    ok, wet = (
        np.stack(t) for t in zip(*(r["labels"]["green_nir"] for r in rows.values()))
    )
    zone = place.scene.masks["reach"]
    active = zone & (ok.sum(axis=0) >= 3)
    vote = (ok & wet).sum(axis=0)
    both = active & (vote > 0) & (vote < ok.sum(axis=0))
    grid = Network.build(active, active)
    prior = Surface.fit(h, ok[:, active], wet[:, active], 3.89)
    return dict(fit=prior, grid=grid, observed=both, bank=upper(omit)["bank"])


def propose(state, record, place, base):
    level = record["stage"]
    flow = record["discharge"]
    valid = place.scene.masks["reach"]
    initial = base["contact"]
    costs = state["fit"].costs(level)
    free = state["grid"].solve(*costs, 0.0)
    tight = state["grid"].solve(*costs, 0.5)
    assert np.array_equal(free[state["grid"].kept], costs[-1])
    candidates = dict(
        plain=np.where(state["grid"].kept, free, initial),
        paired=np.where(state["observed"], free, initial),
        graph=np.where(state["grid"].kept, tight, initial),
    )
    outputs = {k: base[k] for k in BASES}
    for key, area in [*candidates.items(), ("contact", initial)]:
        strict = reach(area, base["static"], ~valid)
        connected = reach(area | base["clipped"], base["clipped"], ~valid) & area
        assert not np.any(connected & ~area) and not np.any(strict & ~area)
        outputs[key] = area
        outputs[key + "_visible"] = np.where(valid, strict, initial)
        outputs[key + "_water"] = np.where(valid, connected, initial)
        for mode, onset in [("flow", flow > 100.0), ("bank", level >= state["bank"])]:
            outputs[key + "_" + mode] = base["terrain"] if onset else area
    return outputs


def run(series, archive, development):
    place = Placement()
    results = {"native": {}, "coarse": {}}
    dates = {}
    folds = {}
    for year in sorted(set(d[:4] for d in series)) if development else ["none"]:
        earlier = {d: v for d, v in archive.items() if d[:4] != year}
        fit = train(place, earlier, year)
        folds[year] = dict(
            days=sorted(earlier),
            bank=fit["bank"],
            covered=int(fit["grid"].count),
            paired=int(fit["observed"].sum()),
        )
        last = {}
        for d, row in sorted(series.items(), key=lambda v: v[1]["stage"]):
            if development and d[:4] != year:
                continue
            assert d not in earlier
            raw, _, _ = place.models(d, row)
            pred = propose(fit, row, place, raw)
            for key in ("plain", "graph", "paired"):
                if key in last:
                    assert not np.any(last[key] & ~pred[key])
                last[key] = pred[key]
            for name in results:
                results[name][d] = eval_scene(
                    pred, row, place.scene.masks, name == "coarse"
                )
            dates[d] = dict(
                stage=row["stage"],
                discharge=row["discharge"],
                reach=results["native"][d]["green_nir"]["reach"],
                lower=results["native"][d]["green_nir"]["lower"],
            )
    groups = summarize(series, results)
    checked = compare(groups)
    candidates = []
    for key in groups["all"]["scores"]["native_lower_green_nir"]:
        ok = True
        for region in ("lower", "reach"):
            for op in ("green_nir", "green_swir"):
                v = groups["all"]["scores"]["native_" + region + "_" + op]
                ok &= (
                    v[key]["wrong"] < v["contact"]["wrong"]
                    and v[key]["iou"] > v["contact"]["iou"]
                )
        if ok:
            candidates.append(key)
    return dict(
        folds=folds,
        dates=dates,
        columns=KEYS,
        groups=groups,
        qualify=checked,
        diagnostic=candidates,
    )


def report(out):
    print(out["qualify"], out["diagnostic"])
    for part, results in out["groups"].items():
        for name in ("lower", "reach"):
            values = results["scores"]["native_" + name + "_green_nir"]
            print(
                part,
                name,
                {
                    k: values[k]["wrong"]
                    for k in (
                        "terrain",
                        "contact",
                        "contact_flow",
                        "plain",
                        "graph",
                        "paired",
                        "plain_water",
                        "graph_visible",
                        "graph_water",
                    )
                },
            )


def match(candidate, control):
    for label, group in control["groups"].items():
        for name, quantities in group["scores"].items():
            for k in BASES:
                assert candidate["groups"][label]["scores"][name][k] == quantities[k]


if __name__ == "__main__":
    records = cases("first")
    out = run(records, records, True)
    out.update(source=digest(HERE / "placement.json"), checks=checks())
    match(out, read(HERE / "placement.json"))
    report(out)
    emit(out, "activation")
