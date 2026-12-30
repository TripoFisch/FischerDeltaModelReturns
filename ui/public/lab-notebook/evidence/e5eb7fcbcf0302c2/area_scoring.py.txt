"""Score fixed earlier volume estimates. Held folds and all available same-camera checks."""

from collections import defaultdict
import numpy as np
from outlet_sources import HERE, SOURCE, emit, read, sha, FLOOD
from score_exchange import camera, screens, count, pass_gate
from rebank_inputs import scene


def run():
    source = HERE / "area_states.json"
    inputs = read(source)
    old = read(SOURCE / "projection.json")["scores"]
    static = read(HERE / "shoreline.json")["scores"]["airport"]["primary"]
    rebalanced = read(HERE / "dynamic_shore.json")["scores"]["airport"]["primary"]
    g, h, v = camera()
    states = defaultdict(dict)
    for r in inputs["states"]:
        group = states[r["target"], r["method"], r["law"]]
        assert r["training"] not in group
        group[r["training"]] = r
    for r in g["steps"]:
        mode = "fixed" if r["rate"] == "jones" else "previous"
        states[r["target"], "original", mode][r["training"]] = dict(
            end_m3=r["remaining_m3"], end_m=r["h"]
        )
    for dataset, law in [("flow", "gross"), ("dynamic", "curve")]:
        original = read(HERE / (dataset + ".json"))
        for row in original["forecasts"]:
            item = dict(zip(original["columns"], row, strict=True))
            if (
                item["source"] == "airport"
                and item["case"] == "primary"
                and item["law"] == law
            ):
                states[item["target"], "original", law][item["training"]] = item
    tables = {}
    for d in FLOOD[2:]:
        if d == FLOOD[-1]:
            valid, water = scene(d)
            choices = {"direct": ((valid & g["dry"])[g["use"]], water[g["use"]])}
        else:
            choices = screens(g, d)
        scores = tables[d] = {}
        for (day, key, law), pair in states.items():
            if day != d:
                continue
            assert set(pair) == {0, 1}
            pred = np.where(g["fold"] == 0, pair[1]["end_m3"], pair[0]["end_m3"]) > v
            assert np.array_equal(
                pred, np.where(g["fold"] == 0, pair[1]["end_m"], pair[0]["end_m"]) > h
            )
            valid, truth = choices["direct"]
            record = dict(
                direct=count(valid, truth, pred),
                folds=[count(valid & (g["fold"] != p), truth, pred) for p in (0, 1)],
                labels={
                    name: count(ok, y, pred)
                    for name, (ok, y) in choices.items()
                    if name != "direct"
                },
            )
            if key == "original":
                if law in ("previous", "fixed"):
                    ref = old["volume" if law == "previous" else "jones"][d]["area"][
                        "total"
                    ]
                else:
                    ref = (static if law == "gross" else rebalanced)[d][law]["direct"]
                assert all(value == ref[k] for k, value in record["direct"].items())
            scores.setdefault(key, {})[law] = record
    gates = []
    for law in ("previous", "fixed", "gross", "curve"):
        for method in tables[FLOOD[3]]:
            if method == "original":
                continue
            days = [d for d in FLOOD[2:4] if method in tables[d]]
            better = []
            for d in days:
                candidate = tables[d][method][law]
                for reference in sorted(set(["previous", "fixed", law])):
                    base = tables[d]["original"][reference]
                    better.append(
                        dict(
                            day=d,
                            reference=reference,
                            direct=pass_gate(candidate["direct"], base["direct"]),
                            halves=all(
                                pass_gate(c, b)
                                for c, b in zip(candidate["folds"], base["folds"])
                            ),
                            labels=all(
                                pass_gate(candidate["labels"][k], base["labels"][k])
                                for k in base["labels"]
                            ),
                        )
                    )
            gates.append(
                dict(
                    law=law,
                    method=method,
                    support=days,
                    both_dates=len(days) == 2,
                    passed=len(days) == 2
                    and all(
                        row["direct"] and row["halves"] and row["labels"]
                        for row in better
                    ),
                    checks=better,
                )
            )
    emit(
        dict(scores=tables, comparisons=gates, states_sha256=sha(source)), "area_scores"
    )
    print("passes", sum(item["passed"] for item in gates))
    for d, rows in tables.items():
        for k, x in rows.items():
            print(
                d,
                k,
                " ".join(
                    name + "=" + str(val["direct"]["wrong"]) for name, val in x.items()
                ),
            )


if __name__ == "__main__":
    run()
