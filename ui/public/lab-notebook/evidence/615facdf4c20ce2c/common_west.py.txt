"""All arms share the same gauge order, restart chain, forcing and water."""

import json
from pathlib import Path

import numpy as np
import pool_start
import western
from audit import series
from gradient import HOL
from ledger import HERE as PRIOR
from transport_trials import load, receipt, setup, stations, water_check

HERE = Path(__file__).resolve().parent
CASES = ("aug19", "sep03", "oct03", "oct18", "nov02", "nov19")
DSJ = "Dutch Slough at Jersey Island"
EMM = "Sacramento R at Emmaton"


def frozen(case):
    state = load(case)
    data = json.loads((PRIOR / "receipts.json").read_bytes())["packages"][case]
    warm = json.loads(Path(case + "-warm.json").read_bytes())
    for k in ("origin", "package", "issue", "end", "state", "truth", "water"):
        assert data[k] == warm[k], k
    p = PRIOR / (case + "-inputs.json")
    proof = json.loads(p.read_bytes()) if p.exists() else receipt(case)
    water_check(state[0], proof)
    return state, proof


def restart(case, state, exact=True):
    water, _, g, issue, _, tr, _clock, given, held, *_ = state
    setup(case, "river", state, False)
    prior = tr.c.copy()
    report = western.apply(state)
    if exact:
        assert report == series(case, "west")[0]["western"]
    pool_start.apply(g, water, tr, issue, "franks_tract", tr.c - prior, 90000)
    obs = stations("river", case, g, given, held) + [
        next(x for x in given if x[0] == HOL)
    ]
    obs.extend(o for o in given if o[1:] not in [s[1:] for s in obs])
    with np.load(PRIOR / (case + "-observed.npz")) as f:
        assert [o[0] for o in obs] == f["names"].tolist()
    return obs
