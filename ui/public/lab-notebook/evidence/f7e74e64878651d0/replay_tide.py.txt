"""Use the verified starting method and fixed observations on identical water."""

import json
from pathlib import Path

import common_west
import numpy as np
import warm
from common_west import EMM, HOL, PRIOR, frozen, stations, water_check, western
from common_west import HERE as WEST
from west_start import initialize, sample_in_arm

CASES = common_west.CASES
qd = warm.qd

HERE = Path(__file__).resolve().parent
TARGET = {
    106: "Old R at Bacon Island",
    144: "Middle R at Middle River",
    310: "Threemile Slough at San Joaquin R",
    430: "Sacramento R at Rio Vista Bridge",
    495: EMM,
}
CENTRAL = (106, 144)
NORTH = (310, 430)
CH = (*CENTRAL, *NORTH, 495)


def save(name, data, check=False):
    text = (
        json.dumps(data, indent=1, allow_nan=False, default=lambda x: x.item()) + "\n"
    )
    p = HERE / name
    if check:
        assert p.read_text() == text, name
    else:
        p.write_text(text)


def start(case):
    state, proof = frozen(case)
    w, _src, g, issue, _last, tr, clock, given, held, history, values = state
    info = initialize(
        western.CFG,
        g,
        w,
        tr,
        issue,
        clock[issue - 300 : issue + 1],
        history,
        given,
        values,
    )
    obs = stations("river", case, g, given, held) + [
        next(x for x in given if x[0] == HOL)
    ]
    obs.extend(o for o in given if o[1:] not in [s[1:] for s in obs])
    obs = [sample_in_arm(g, s) for s in obs]
    with np.load(PRIOR / (case + "-observed.npz")) as z:
        assert z["names"].tolist() == [s[0] for s in obs]
    return state, proof, obs, info


def validate(case, state, proof, rr, y, b, minimum):
    water_check(state[0], proof)
    ratio = abs(b["unaccounted"]) / b["mass_start"]
    assert ratio < 1e-6 and minimum >= 0 and np.isfinite(y).all()
    t = state[6][rr]
    with np.load(WEST / (case + "-bounded.npz")) as f:
        np.testing.assert_array_equal(t, f["t"])
    return {"minimum": minimum, "residual": ratio, "budget": b}
