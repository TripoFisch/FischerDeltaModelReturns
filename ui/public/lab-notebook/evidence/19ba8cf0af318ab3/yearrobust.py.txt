"""Test every offset and warming/cooling split without changing the weather model."""

import json

import numpy as np
from seasonal_check import ENTRY, GROUPS, NAMES, U, obtain, scores
from yearpulse import compute, energy, partition, pulse

METHODS = ("hold", "short", "direct", "entry")


def slices(x, rho):
    effect = np.zeros((142, 12))
    for i in range(142):
        heating = energy(x, x["times"], i)
        for j in np.flatnonzero(x["active"][i]):
            _, dose, _ = partition(x, rho, i, j, heating)
            effect[i, j] = pulse(dose, rho[j], discount=True)[-1]
    return {"warming": effect > 0, "cooling": effect < 0, "inactive": effect == 0}


def run():
    x, rho = obtain()
    entry, counts = compute(x, rho)
    shape = (142, 12, 14, 24)
    truth = x["truth"].reshape(shape)
    matrix = {k: (entry if k == "entry" else x)[k].reshape(shape) for k in METHODS}
    masks = slices(x, rho)
    assert sum(counts.values()) == np.sum(masks["warming"] | masks["cooling"])
    doc = {"previous": ENTRY["arrays"], "methods": METHODS, "groups": {}}
    for g, sites in GROUPS.items():
        j = [NAMES.index(s) for s in sites]
        rows = {}
        for i, t in enumerate(x["times"]):
            target = truth[i, j]
            predictions = {k: v[i, j] for k, v in matrix.items()}
            rows[str(t)] = scores(target, predictions, METHODS)
        paired = {}
        for label, mask in masks.items():
            selected = mask[:, j]
            observations = truth[:, j][selected]
            forecast = {k: v[:, j][selected] for k, v in matrix.items()}
            paired[label] = {}
            for block, l in (("all", slice(0, 14)), ("day14", slice(13, 14))):
                paired[label][block] = scores(
                    observations[:, l],
                    {k: v[:, l] for k, v in forecast.items()},
                    METHODS,
                )
        doc["groups"][g] = {"dates": rows, "signals": paired}
    (U / "yearrobust.json").write_text(
        json.dumps(doc, separators=(",", ":"), allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
