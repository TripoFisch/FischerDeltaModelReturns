"""Rebuild the tract-wide control ledger and verify archived station series."""

import hashlib
import json
import sys

import numpy as np
from exchange import CASES, PORTS
from exchange import HERE as PREV
from gradient import inputs

from ledger import HERE, verify


def series(case, arm):
    path = HERE / (case + "-" + arm + ".npz")
    rec = json.loads(path.with_suffix(".json").read_bytes())
    assert hashlib.sha256(path.read_bytes()).hexdigest() == rec["sha256"]
    assert rec["minimum"] >= 0 and rec["budget"] < 1e-6
    with np.load(path) as f:
        return rec, dict(f)


def describe(row, seconds):
    vi, mi, vo, mo = row
    assert vi > 0 and vo > 0
    return {
        "in_m3s": vi / seconds,
        "out_m3s": vo / seconds,
        "in_ec": mi / vi,
        "out_ec": mo / vo,
        "net_m3s": (vi - vo) / seconds,
        "net_load": (mi - mo) / seconds,
    }


def audit(case):
    rec, d = series(case, "mixed")
    geo = json.loads((HERE / "sectors.json").read_bytes())
    q = d["ports"]
    assert len(q) == rec["steps"] == len(d["t"]) * 3
    for key, val in verify(q, d["balance"]).items():
        assert val == rec[key]
    with np.load(PREV / (case + "-storage.npz")) as old:
        np.testing.assert_allclose(
            q[:, 0, [2, 3, 0, 1]], old["ledger"][:, :4], rtol=1e-8, atol=1e-5
        )
    with (
        np.load(PREV / (case + "-hol.npz")) as hol,
        np.load(PORTS / (case + "-river.npz")) as ref,
    ):
        np.testing.assert_array_equal(
            d["y"], np.column_stack([ref["control"], hol["hol"]])
        )
    east = np.array(geo["east"], dtype=bool)
    t = len(q) * 300
    out = {
        str(n): describe(r, t) for n, r in zip(geo["nodes"], q.sum(axis=0), strict=True)
    }
    for name, side in [("west", ~east), ("east", east)]:
        out[name] = describe(q[:, side].sum(axis=(0, 1)), t)
    return out


if __name__ == "__main__":
    inputs()
    summaries = {case: audit(case) for case in CASES}
    path = HERE / "audit.json"
    if "--check" in sys.argv:
        assert json.loads(path.read_bytes()) == summaries
    else:
        path.write_text(json.dumps(summaries, allow_nan=False, indent=2) + "\n")
    for case, d in summaries.items():
        print(
            case,
            [
                (n, round(r["in_m3s"]), round(r["in_ec"]), round(r["out_ec"]))
                for n, r in d.items()
            ],
        )
