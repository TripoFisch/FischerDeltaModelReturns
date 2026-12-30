"""Paired estimates on the same cells. All spatial methods get identical targets."""

from inputs import emit, HERE, digest
from pixels import cases
from measure import counts, labels, blocks, combine, KEYS
from channel_grid import Placement
from support import group


def eval_scene(prediction, row, regions, coarse=False):
    scores = {}
    names = list(prediction)
    masks = {k: blocks(m) > 4 if coarse else m for k, m in prediction.items()}
    for op, (valid, observed) in labels(row).items():
        if coarse:
            observed = blocks(observed) > 4
        scopes = scores[op] = {}
        for key, mask in regions.items():
            active = valid & mask
            if coarse:
                active = blocks(active) == 9
            scopes[key] = {k: counts(active, observed, masks[k]) for k in names}
    return scores


def pool(scores, dates, op, region):
    sample = [scores[d][op][region] for d in dates]
    return {arm: combine(day[arm] for day in sample) for arm in sample[0]}


def classes(data):
    split = {}
    for label in ("all", "low", "moderate", "broad", "high"):
        ids = [
            d
            for d, r in data.items()
            if label == "all"
            or label == group(r["discharge"])
            or (label == "high" and r["discharge"] > 100.0)
        ]
        if ids:
            split[label] = ids
    return split


def summarize(data, runs):
    results = {}
    for key, ids in classes(data).items():
        if key not in ("all", "low", "moderate", "broad", "high"):
            continue
        report = results[key] = dict(n=len(ids), scores={})
        for name, domains in runs.items():
            for region in ("reach", "lower", "corridor", "section", "grid"):
                if name == "coarse" and region not in ("reach", "lower"):
                    continue
                if key != "all" and region in ("grid", "section", "corridor"):
                    continue
                for op in ("green_nir", "green_swir", "scene", "agreement"):
                    if op == "agreement" and region in ("grid", "section", "corridor"):
                        continue
                    if name == "coarse" and op in ("scene", "agreement"):
                        continue
                    block = pool(domains, ids, op, region)
                    # Pooled counts are sufficient to reconstruct all rates.
                    full = (
                        name == "native"
                        and region in ("reach", "lower")
                        and op in ("green_nir", "green_swir")
                    )
                    scope = "_".join((name, region, op))
                    report["scores"][scope] = (
                        block if full else {k: s["counts"] for k, s in block.items()}
                    )
    return results


def compare(measures):
    passed = []
    selected = measures["all"]["scores"]["native_reach_green_nir"]
    for arm in selected:
        good = all(k in measures for k in ("moderate", "broad", "high"))
        for region in ("reach", "lower"):
            for sensor in ("green_nir", "green_swir"):
                k = "native_" + region + "_" + sensor
                all0 = measures["all"]["scores"][k]
                actual = all0[arm]
                for baseline in ("static", "terrain"):
                    test = all0[baseline]
                    good &= (
                        actual["wrong"] < test["wrong"] and actual["iou"] > test["iou"]
                    )
                for rate in ("false_wet_rate", "missed_wet_rate"):
                    test = all0["reference"]
                    good &= (
                        actual[rate] is not None
                        and test[rate] is not None
                        and actual[rate] <= test[rate]
                    )
                if "high" in measures:
                    high = measures["high"]["scores"][k]
                    good &= high[arm]["wrong"] <= high["terrain"]["wrong"]
        if good:
            passed.append(arm)
    return passed


def compute(data):
    prototype = Placement()
    outputs = dict(native={}, coarse={})
    records = {}
    for d, row in data.items():
        masks, expected, flags = prototype.models(d, row)
        for key in outputs:
            outputs[key][d] = eval_scene(
                masks, row, prototype.scene.masks, key == "coarse"
            )
        records[d] = dict(
            widths=expected,
            unsupported=flags,
            group=group(row["discharge"]),
            reach=outputs["native"][d]["green_nir"]["reach"],
            lower=outputs["native"][d]["green_nir"]["lower"],
        )
    groups = summarize(data, outputs)
    return dict(
        source=digest(HERE / "geometry.json"),
        dates=records,
        columns=KEYS,
        groups=groups,
        qualify=compare(groups),
    )


def display(result):
    print("qualified", result["qualify"])
    for key, r in result["groups"].items():
        for region in ("reach", "lower"):
            q = r["scores"]["native_" + region + "_green_nir"]
            print(
                key,
                region,
                r["n"],
                q["reference"]["counts"][:2],
                {
                    k: v["wrong"]
                    for k, v in q.items()
                    if k
                    in (
                        "static",
                        "terrain",
                        "reference",
                        "stage",
                        "clipped",
                        "contact",
                        "combined",
                    )
                },
            )


if __name__ == "__main__":
    result = compute(cases("first"))
    display(result)
    emit(result, "placement")
