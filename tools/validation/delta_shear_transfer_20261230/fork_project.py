"""Build only seven mapped channel projections. Keep the original records local."""
import json
import pickle
from pathlib import Path
import sys

import numpy as np

from fdmr_plugins.dsm2.operated_quality import clock_of
from shear import advance, coefficients
from shear_score import get, digest, W, CASES

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "bay_miner_seasons_20261227"
SITES = {"SUT": 379, "SSS": 383, "FPT": 414, "SDC": 421, "GSS": 366, "GES": 423, "DLC": 365}
DATES = {"09-03": "sep03", "10-03": "oct03", "11-02": "nov02"}


def project(d, folder):
    label = DATES[d]
    net, q, _ = get(d)
    source = W / d / "network.pickle"
    assert digest(source) == CASES[d]["water_sha256"]
    with source.open("rb") as f:
        g, h, _, z = pickle.load(f)
    ticks = clock_of(g, h)
    ix = np.flatnonzero((ticks > CASES[d]["issue"]) & (ticks <= CASES[d]["last"]) & (ticks % 900 == 0))
    np.testing.assert_array_equal(ticks[ix], net["clock"])
    keys = np.array([g.channel_ids.index(v) for v in SITES.values()])
    net["fractions"] = np.full(len(keys), 0.5)
    _, _, excess, weight = coefficients(net)
    correction, integrity = advance(net, q, keys, excess, weight)
    base = np.stack([q[3::3, keys],
                     np.column_stack([(z[i][ix, 0].astype(float) + z[i][ix, -1].astype(float)) / 2
                                      for i in keys])], axis=2)
    candidate = base + correction
    ref = OLD / ("seasonbend-" + label + "-control.npz")
    receipt = json.loads(ref.with_suffix(".json").read_text())
    assert digest(ref) == receipt["sources"][ref.name]
    assert receipt["origin"] == CASES[d]["issue"] and receipt["end"] == CASES[d]["last"]
    with np.load(ref, allow_pickle=False) as r:
        i = [list(r["ids"]).index(ch) for ch in SITES.values()]
        np.testing.assert_array_equal(r["t"][3::3], net["clock"])
        links = [(g.node_ids[g.net.up[k]], g.node_ids[g.net.down[k]]) for k in keys]
        np.testing.assert_array_equal(r["edges"][i], links)
        dsm = np.stack([r[s][3::3, i].astype(float).mean(axis=2) for s in ["ref", "ref_z"]], axis=2)
        previous = np.stack([r[s][3::3, i].astype(float).mean(axis=2) for s in ["q", "z"]], axis=2)
    assert all(x.shape == (1344, 7, 2) and np.isfinite(x).all() for x in (base, candidate, previous, dsm))
    np.savez(folder / (label + ".npz"), base=base, shear=candidate, dsm=dsm, earlier=previous, t=net["clock"])
    delta = abs(base - previous).max(axis=(0, 1))
    record = dict(day=d, label=label, origin=receipt["origin"], end=receipt["end"], channels=SITES,
                  water_sha256=CASES[d]["water_sha256"], archive_sha256=digest(ref), checks=integrity,
                  control_max_differences=delta.tolist())
    (folder / (label + ".json")).write_text(json.dumps(record, indent=1) + "\n")
    print(d, delta, flush=True)


if __name__ == "__main__":
    for code in DATES:
        project(code, Path(sys.argv[1]))
