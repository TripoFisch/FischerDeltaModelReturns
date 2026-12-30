"""Run the pressure corrections with both station groups simultaneous."""
import sys
import json
from pathlib import Path
import numpy as np

from fork_project import DATES, SITES
from get_meter import sha
from shear_score import get, X
from water import SITES as TURNER
from bank_terms import read, solve, terms, MODES, BANKS


def replay(day, src, dest):
    bank = read()
    assert sha(X / "turnerfork" / (day + ".npz")) == bank["inputs"][day]["digest"]
    net, q, through = get(day)
    codes = list(net["codes"])
    fork = [codes.index(s) for s in SITES.values()]
    keys = np.r_[through, fork].astype(int)
    fractions = np.r_[net["fractions"], np.full(len(fork), .5)]
    label = DATES[day]
    with np.load(src / (label + ".npz"), allow_pickle=False) as f:
        np.testing.assert_array_equal(net["clock"], f["t"])
        arrays = {"t": f["t"]}
        control = f["base"]
        np.testing.assert_allclose(control[:, :, 0], q[3::3, fork], atol=1.e-9)
    turner = np.stack([np.column_stack([net[s+"q"], net[s+"z"]]) for s in TURNER], axis=1)
    report = dict(day=day, profiles=sha(BANKS), runs={})
    for method in MODES:
        selected, extra, k = terms(net, method, bank)
        correction, stats = solve(net, q, keys, fractions, extra, k)
        if method == "identity":
            assert not correction.any()
        report["channels"] = selected
        report["runs"][method] = stats
        arrays[method] = control + correction[:, len(through):]
        arrays[method + "_turner"] = turner + correction[:, :len(through)]
    np.savez(dest / (label + ".npz"), **arrays)
    (dest / (label + ".json")).write_text(json.dumps(report, indent=1, allow_nan=False) + "\n")
    print(day, len(selected), max(v["largest_m"] for v in report["runs"].values()), flush=True)


if __name__ == "__main__":
    replay(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
