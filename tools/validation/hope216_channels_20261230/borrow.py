"""One coarse shoreline vote, a bounded area correction and a spatial split."""

import numpy as np
from scipy.ndimage import distance_transform_edt
from inputs import HERE, read, emit, digest
from pixels import cases
from placement import eval_scene, summarize, compare
from channel_grid import Placement
from activation import train, propose, BASES
from series import training
from compartments import monotone, scalar
from fringe_core import ranking
from measure import KEYS


def area_reference(era, mask):
    available = training()
    n, m = mask.shape
    complete = mask.reshape(n // 3, 3, m // 3, 3).all(axis=(1, 3))
    # Each source date gets one vote only if the footprint is well observed.
    amounts = []
    for d, r in available.items():
        if d[:4] == era:
            continue
        ok, wet = r["qa"]
        valid = ok & complete
        if valid.sum() >= 0.65 * complete.sum():
            amounts.append((r["stage"], (valid & wet).sum() / valid.sum()))
    assert len(amounts) >= 6
    return monotone(*zip(*amounts))


def budget(first, later, scope, distance, fraction):
    n1 = (first & scope).sum()
    n2 = (later & scope).sum()
    wanted = np.clip(fraction * scope.sum(), min(n1, n2), max(n1, n2))
    add = wanted > n2
    can = scope & (later != first) & (first == add)
    answer = later.copy()
    if can.any():
        relative, tied = ranking([distance[can] * (1.0 if add else -1.0)])
        select = relative < abs(wanted - n2) / can.sum()
        answer[can] = np.where(select, first[can], later[can])
        assert abs((answer & scope).sum() - wanted) <= 0.5 * tied * can.sum() + 1.0e-8
    else:
        assert abs(n2 - wanted) < 1.0e-8
    assert not np.any((answer != later) & ~can)
    return answer


def hypotheses(state, r, base, raw, area, site, cut, dist):
    active = state["grid"].kept
    h = r["stage"]
    costs = state["fit"].costs(h)
    results = {k: raw[k] for k in (*BASES, "graph_flow", "graph", "contact_flow")}
    for origin, price in [("contact", 1), ("contact", 3), ("terrain", 1)]:
        visible = base[origin][active]
        scores = (costs[0] + price * visible, costs[1] + price * (~visible), costs[2])
        estimate = state["grid"].solve(*scores, 0.5)
        results[origin + str(price)] = np.where(active, estimate, base["contact"])
    results["limited"] = budget(
        base["contact"], raw["graph"], site["reach"], dist, scalar(area, h)
    )
    for suffix, default in [
        ("fixed", base["contact"]),
        ("water", base["terrain"] if h > cut else base["contact"]),
    ]:
        results["split_" + suffix] = np.where(site["corridor"], raw["graph"], default)
    return results


def run(dataset, archive, development):
    placement = Placement()
    place = placement.scene.masks
    distance = distance_transform_edt(placement.hydro < 0.5)
    scores = {"native": {}, "coarse": {}}
    records = {}
    folds = {}
    for y in sorted({d[:4] for d in dataset}) if development else ["none"]:
        first = {d: r for d, r in archive.items() if d[:4] != y}
        active = train(placement, first, y)
        area = area_reference(y, place["reach"])
        cutoff = max(r["stage"] for r in first.values() if r["discharge"] < 50.0)
        folds[y] = dict(
            training=sorted(first), earlier_heights=len(area[0]), cutoff=cutoff
        )
        prior = {}
        for d, r in sorted(dataset.items(), key=lambda v: v[1]["stage"]):
            if development and d[:4] != y:
                continue
            assert d not in first
            base, *_ = placement.models(d, r)
            raw = propose(active, r, placement, base)
            arms = hypotheses(active, r, base, raw, area, place, cutoff, distance)
            for k in ("contact1", "contact3", "terrain1"):
                if k in prior:
                    assert not (prior[k] & ~arms[k]).any()
                prior[k] = arms[k]
            for name in scores:
                scores[name][d] = eval_scene(arms, r, place, name == "coarse")
            records[d] = dict(
                stage=r["stage"],
                flow=r["discharge"],
                reach=scores["native"][d]["green_nir"]["reach"],
                lower=scores["native"][d]["green_nir"]["lower"],
            )
    totals = summarize(dataset, scores)
    return dict(
        folds=folds, columns=KEYS, dates=records, groups=totals, qualify=compare(totals)
    )


def display(result):
    print("passes", result["qualify"])
    for label, r in result["groups"].items():
        for scope in ("reach", "lower"):
            row = r["scores"]["native_" + scope + "_green_nir"]
            print(
                label,
                scope,
                {
                    k: v["wrong"]
                    for k, v in row.items()
                    if k not in ("reference", "static", "combined", "contact_flow")
                },
            )


if __name__ == "__main__":
    records = cases("first")
    result = run(records, records, True)
    result["source"] = digest(HERE / "activation.json")
    prior = read(HERE / "activation.json")
    for key, group in result["groups"].items():
        for name, axis in group["scores"].items():
            for k in (*BASES, "graph_flow", "graph"):
                assert axis[k] == prior["groups"][key]["scores"][name][k]
    display(result)
    emit(result, "borrow")
