"""Observe the two terminal dates without assimilating the intermediate picture."""

import numpy as np
from outlet_sources import HERE, FLOOD, read, sha, emit
from middle_states import support
from shared_volume import volume_map
from score_exchange import count, screens
from rebank_inputs import scene


def run():
    source = HERE / "depletion.json"
    rows = read(source)["training"]
    by_phase = {r["training"]: r for r in rows}
    g, _ = support()
    table = volume_map(g, 0.5)
    results = {}
    passes = {}
    for i, d in enumerate(FLOOD[3:]):
        if i == 0:
            choices = screens(g, d)
        else:
            clear, wet = scene(d)
            choices = {"direct": ((clear & g["dry"])[g["use"]], wet[g["use"]])}
        day = results[d] = {}
        for family in ("prior", "hindsight"):
            part = day[family] = {}
            for law in rows[0][family]:
                a, b = [by_phase[p][family][law]["volume_m3"][i] for p in (0, 1)]
                pred = table < np.where(g["fold"] == 0, b, a)
                valid, truth = choices["direct"]
                part[law] = dict(
                    direct=count(valid, truth, pred),
                    halves=[
                        count(valid & (g["fold"] != p), truth, pred) for p in (0, 1)
                    ],
                    optical={
                        k: count(v, y, pred)
                        for k, (v, y) in choices.items()
                        if k != "direct"
                    },
                )
                r = part[law]["direct"]
                print(d, family, law, r["wrong"], r["false"], r["missed"])
    comparison = next(
        r
        for r in read(HERE / "middle_scores.json")["tests"]
        if r["target"] == FLOOD[3] and r["method"] == "direct" and r["alpha"] == 0.5
    )
    assert (
        results[FLOOD[3]]["hindsight"]["old_straight"]["direct"]
        == comparison["results"]["volume"]["direct"]
    )
    for family, variants in results[FLOOD[3]].items():
        for k, details in variants.items():
            control = "old_straight" if k.startswith("old") else "straight"
            passes[k] = bool(
                details["direct"]["wrong"]
                < results[FLOOD[3]]["hindsight"][control]["direct"]["wrong"]
                and results[FLOOD[4]][family][k]["direct"]["wrong"]
                <= results[FLOOD[4]]["hindsight"][control]["direct"]["wrong"]
            )
    emit(
        dict(scores=results, versus_line=passes, states_sha256=sha(source)),
        "depletion_scores",
    )
    print("better than endpoint line on 22 April with no May loss", passes)


if __name__ == "__main__":
    run()
