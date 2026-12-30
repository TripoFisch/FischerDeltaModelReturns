"""Opposite-half errors and wet-count coverage for frozen single-picture estimates."""

from collections import defaultdict
import numpy as np
from outlet_sources import HERE, SOURCE, FLOOD, emit, read, sha
from score_exchange import count, screens, camera, pass_gate
from rebank_inputs import scene


def tally(valid, truth, low, middle, upper):
    r = count(valid, truth, middle)
    r.update(
        observed=int((valid & truth).sum()),
        lower=int((valid & low).sum()),
        upper=int((valid & upper).sum()),
    )
    r["covered"] = r["lower"] <= r["observed"] <= r["upper"]
    return r


def run():
    g, _, v = camera()
    sources = HERE / "single_states.json"
    grouped = defaultdict(dict)
    for row in read(sources)["states"]:
        grouped[row["mode"], row["target"]][row["training"]] = row
    previous = read(SOURCE / "projection.json")["scores"]["jones"]
    board = {}
    for d in FLOOD[2:]:
        if d == FLOOD[-1]:
            clear, water = scene(d)
            choices = {"direct": ((clear & g["dry"])[g["use"]], water[g["use"]])}
        else:
            choices = screens(g, d)
        scores = board[d] = {}
        for (method, day), pair in grouped.items():
            if day != d:
                continue
            if any("proposal_m3" not in r for r in pair.values()):
                scores[method] = dict(unavailable=True)
                continue
            low, mid, high = [
                np.where(
                    g["fold"] == 0, pair[1]["proposal_m3"][i], pair[0]["proposal_m3"][i]
                )
                > v
                for i in range(3)
            ]
            assert np.all(low <= mid) and np.all(mid <= high)
            valid, truth = choices["direct"]
            combined = tally(valid, truth, low, mid, high)
            halves = [
                tally(valid & (g["fold"] != p), truth, low, mid, high) for p in (0, 1)
            ]
            assert all(
                combined[k] == sum(r[k] for r in halves)
                for k in ("false", "missed", "observed", "lower", "upper")
            )
            checks = {
                k: count(ok, y, mid) for k, (ok, y) in choices.items() if k != "direct"
            }
            scores[method] = dict(direct=combined, halves=halves, optical=checks)
            if method == "original":
                assert all(
                    combined[k] == previous[d]["area"]["total"][k]
                    for k in ("n", "wrong", "false", "missed")
                )
    gates = {}
    for method in board[FLOOD[2]]:
        if method == "original":
            continue
        checks = {}
        for d, scores in board.items():
            x, y = scores[method], scores["original"]
            if x.get("unavailable"):
                checks[d] = dict(unavailable=True, passed=False)
                continue

            def test(a, b):
                if d != FLOOD[-1]:
                    return pass_gate(a, b)
                return a["false"] <= b["false"] and a["missed"] <= b["missed"]

            first = test(x["direct"], y["direct"])
            folds = all(test(a, b) for a, b in zip(x["halves"], y["halves"]))
            labels = all(test(x["optical"][k], b) for k, b in y["optical"].items())
            checks[d] = dict(
                pooled=first,
                folds=folds,
                optical=labels,
                passed=first and folds and labels,
            )
        gates[method] = dict(
            days=checks, passed=all(x["passed"] for x in checks.values())
        )
    emit(
        dict(scores=board, comparisons=gates, estimate_sha256=sha(sources)),
        "single_scores",
    )
    print("passes", sum(t["passed"] for t in gates.values()))
    for key in board[FLOOD[2]]:
        print(
            key,
            [
                (
                    s[key]["direct"]["wrong"],
                    s[key]["direct"]["false"],
                    s[key]["direct"]["missed"],
                    s[key]["direct"]["covered"],
                )
                if "direct" in s[key]
                else None
                for s in board.values()
            ],
        )


if __name__ == "__main__":
    run()
