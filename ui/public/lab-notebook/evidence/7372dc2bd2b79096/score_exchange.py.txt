"""Score previously frozen basin states on exact overlapping pixels and independent folds."""

from collections import defaultdict
import numpy as np
from outlet_sources import HERE, SOURCE, emit, read, sha
from rebank_inputs import GEO, scene
from area_receipt import footprint, fraction
from cell_owner import geometry
from optics216 import visible, APRIL
from net_loss import first_majority, critical_volume
from storage216 import Storage
from compare import pixel_area


def camera():
    g = geometry()
    setup = footprint(g)
    cells, weights, _, _ = setup
    levels = g["surface"][cells]
    terrain = Storage(levels, np.empty(0), pixel_area)
    h = first_majority(weights, levels).reshape(g["use"].shape)[g["use"]]
    v = critical_volume(terrain, h)
    for s in g["steps"]:
        drawn, _ = fraction(g, setup, s["h"])
        assert np.array_equal(h < s["h"], drawn > 0.5) and np.array_equal(
            v < s["remaining_m3"], drawn > 0.5
        )
    return g, h, v


def screens(g, day):
    assert day in APRIL
    use = g["use"]
    clear, wet = scene(day)
    dry = g["dry"][use]
    choices, src = visible(day, g["u"], g["v"], dry)
    assert src == read(GEO / "flags.json")["sources"][day]
    out = {"direct": (dry & clear[use], wet[use])}
    # Compare every channel on common, valid pixels, including disputed labels.
    for name, (valid, _, flags) in choices.items():
        for key, label in flags.items():
            out[name + "_" + key] = (valid, label)
    assert len(out) == (11 if day == APRIL[0] else 5)
    return out


def count(valid, truth, prediction):
    false = int((valid & ~truth & prediction).sum())
    missed = int((valid & truth & ~prediction).sum())
    return dict(n=int(valid.sum()), wrong=false + missed, false=false, missed=missed)


def grouped(rows):
    out = defaultdict(dict)
    for r in rows:
        key = (r["target"], r["source"], r["case"], r["law"])
        assert r["training"] not in out[key]
        out[key][r["training"]] = r
    assert all(set(bucket) == {0, 1} for bucket in out.values())
    return out


def pass_gate(proposal, reference):
    return (
        proposal["n"] == reference["n"]
        and proposal["wrong"] < reference["wrong"]
        and proposal["false"] <= reference["false"]
        and proposal["missed"] <= reference["missed"]
    )


def score(rows, failed=None):
    g, h, v = camera()
    refs = read(SOURCE / "projection.json")["scores"]
    scored = {}
    forecasts = grouped(rows)
    days = sorted({key[0] for key in forecasts})
    for day in days:
        support = screens(g, day)
        scope, truth = support["direct"]
        for (target, source, case, law), bundle in forecasts.items():
            if day != target:
                continue

            # Each pixel is predicted from the other training half.
            def at(key):
                return np.where(g["fold"] == 0, bundle[1][key], bundle[0][key])

            prediction = at("end_m3") > v
            assert np.array_equal(prediction, at("end_m") > h)
            ordinary = count(scope, truth, prediction)
            result = dict(
                direct=ordinary,
                static_failures=sum(
                    failed(row)
                    if failed is not None
                    else abs(row["static_error_m3s"] or 0.0) > 1.0e-6
                    for row in bundle.values()
                ),
            )
            if law in ("previous", "fixed"):
                mode = {"previous": "volume", "fixed": "jones"}[law]
                old = refs[mode][day]["area"]["total"]
                assert all(ordinary[k] == old[k] for k in ordinary)
            if case == "primary":
                refined = at("fine_m3") > v
                assert np.array_equal(refined, at("fine_m") > h)
                result.update(
                    refined=count(scope, truth, refined),
                    refined_changes=int((scope & (prediction != refined)).sum()),
                    folds=[
                        count(scope & (g["fold"] != p), truth, prediction)
                        for p in (0, 1)
                    ],
                    alternate={
                        name: count(selected, choice, prediction)
                        for name, (selected, choice) in support.items()
                        if name != "direct"
                    },
                )
                assert all(
                    ordinary[k] == sum(f[k] for f in result["folds"]) for k in ordinary
                )
            scored.setdefault(source, {}).setdefault(case, {}).setdefault(day, {})[
                law
            ] = result
    gates = []
    for source, run in scored.items():
        for case, data in run.items():
            for law in sorted(data[days[0]]):
                trials = [data[d][law] for d in days]
                gates.append(
                    dict(
                        source=source,
                        case=case,
                        law=law,
                        direct_both=all(
                            pass_gate(item["direct"], data[day][ref]["direct"])
                            for day, item in zip(days, trials)
                            for ref in ("previous", "fixed")
                        ),
                        labels_and_folds_both=(
                            all(
                                pass_gate(
                                    item["alternate"][name],
                                    data[day][ref]["alternate"][name],
                                )
                                for day, item in zip(days, trials)
                                for name in item["alternate"]
                                for ref in ("previous", "fixed")
                            )
                            and all(
                                pass_gate(item["folds"][p], data[day][ref]["folds"][p])
                                for day, item in zip(days, trials)
                                for p in (0, 1)
                                for ref in ("previous", "fixed")
                            )
                        )
                        if case == "primary"
                        else None,
                        feasible_static=all(t["static_failures"] == 0 for t in trials),
                    )
                )
    return dict(scores=scored, gates=gates)


def run():
    path = HERE / "flow.json"
    data = read(path)
    states = [dict(zip(data["columns"], s, strict=True)) for s in data["forecasts"]]
    results = score(states)
    results.update(
        prediction_sha256=sha(path), reference_sha256=sha(SOURCE / "projection.json")
    )
    emit(results, "shoreline")
    for src, r in results["scores"].items():
        for day, c in r["primary"].items():
            print(src, day, "false/missed")
            for law, u in c.items():
                print(
                    law,
                    u["direct"]["wrong"],
                    u["direct"]["false"],
                    u["direct"]["missed"],
                    "infeasible",
                    u["static_failures"],
                )
    print("passed", sum(x["direct_both"] for x in results["gates"]))


if __name__ == "__main__":
    run()
