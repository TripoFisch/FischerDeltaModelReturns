"""Generate new trajectories against fixed open inputs, independently of gauge readings."""
import json
from pathlib import Path
import pickle
import sys

import numpy as np

from fork_project import DATES, SITES
from layers import advance, OPTIONS, SPLIT
from shear_score import get, digest, W, X, CASES

HERE = Path(__file__).resolve().parent
CHECK = HERE.parent / "fork_impedance_20261231" / "receipt.json"
NODES = [(296, 297), (297, 298), (298, 299), (299, 300), (339, 300), (300, 301)]


def generate(day, base, out):
    label = DATES[day]
    source = base / (label + ".npz")
    expected = json.loads(CHECK.read_bytes())["cases"][label]
    path = W / day / "network.pickle"
    assert digest(path) == CASES[day]["water_sha256"] == expected["water"]
    assert digest(source) == expected["source"]
    assert digest(X / "turnerfork" / (day+".npz")) == expected["field"]
    with path.open("rb") as stream:
        graph, _, _, _ = pickle.load(stream)
    idx = [graph.channel_ids.index(c) for c in SPLIT]
    ends = [(int(graph.node_ids[graph.net.up[j]]), int(graph.node_ids[graph.net.down[j]])) for j in idx]
    assert ends == NODES
    net, q, _ = get(day)
    np.testing.assert_array_equal(net["codes"][idx], SPLIT)
    picks = np.array([list(net["codes"]).index(c) for c in SITES.values()])
    with np.load(source, allow_pickle=False) as frozen:
        data = {k:frozen[k] for k in ("t", "base", "earlier", "dsm")}
    np.testing.assert_array_equal(data["t"], net["clock"])
    np.testing.assert_allclose(q[3::3, picks], data["base"][:, :, 0], atol=1.e-10)
    checks = {}
    for mode in OPTIONS:
        change, checks[mode] = advance(net, q, picks, mode)
        data[mode] = data["base"] + change
    destination = out / (label + ".npz")
    np.savez(destination, **data)
    return dict(source=digest(source), field=expected["field"], water=digest(path),
                predictions=digest(destination), node_pairs=ends, checks=checks)


def main(base, out):
    out.mkdir(mode=0o700)
    cases = {label:generate(day, base, out) for day, label in DATES.items()}
    (out/"receipt.json").write_text(json.dumps(dict(cases=cases), indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    main(*(Path(v) for v in sys.argv[1:]))
