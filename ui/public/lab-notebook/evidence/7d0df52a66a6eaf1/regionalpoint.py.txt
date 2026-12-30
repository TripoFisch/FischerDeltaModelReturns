"""Transfer the representative air hypotheses to the registered thermometer controls."""

import os
from functools import lru_cache
from pathlib import Path
from unittest.mock import patch

import numpy as np
from clockgrid import donor_inputs
from jointlag import effect as local
from moisture import daycode, solution
from networklag import SITES, setup
from records import ROOT, load
from regionalheat import MODES, replace_air
from run_weather import archive, cross
from scenes import compose
from sections import review
from targets import LAYOUT, campaign

NAMES = ("physical", *(s + "_" + m for s in MODES for m in ("rolling", "physical")))
REF = (
    load(ROOT / "regionalheat.json") if (ROOT / "regionalheat.json").exists() else None
)


@lru_cache(maxsize=1)
def sources(day):
    if not REF:
        raise ValueError("Verify the registered water runs first")
    with patch.object(campaign, "LOCAL", Path(os.environ["WX"])):
        _, x, data = setup(day)
    case, packet, _, _ = cross.prepare(
        day, Path(os.environ["W"]), Path(os.environ["X"])
    )
    _, sky, _, _ = archive(day)
    t = data["clock"]
    ids = [list(LAYOUT).index("cdec:" + s) for s in campaign.TARGETS]
    at = np.searchsorted(case[-1], t)
    np.testing.assert_array_equal(case[-1][at], t)
    out = {}
    for mode in MODES:
        matrix, details = solution(day, mode)
        assert details == REF["issues"][day]["physics"][mode]
        updated, evidence = replace_air(day, mode, case[3], packet, sky)
        assert all(details[k] == v for k, v in evidence.items())
        _, _, air = cross.inputs(case, updated, "C")
        z = np.column_stack(
            [getattr(air, key)[at] for key in ("air", "dew", "wind", "sun", "cloud")]
        )
        np.testing.assert_allclose(z[:672], data["air"][:672], atol=1e-12, rtol=0)
        np.testing.assert_allclose(z[:, 2:], data["air"][:, 2:], atol=1e-12, rtol=0)
        n = len(t) - 672
        y = matrix["channel"][:n, ids]
        g = matrix["channel_loss"][:n, ids]
        check = np.array([air.flux(j, v) for j, v in zip(at[672:], y, strict=True)])
        np.testing.assert_allclose(
            check, matrix["channel_flux"][:n, ids], rtol=0, atol=1e-10
        )
        study = x | {
            "temperature": y,
            "derivative": g,
            "remaining": campaign.survival(g, x["depth"]),
        }
        inputs = data | {
            "base": y[:, [campaign.TARGETS.index(s) for s in SITES]],
            "air": z,
        }
        feeds, parts = donor_inputs(study, inputs, 0)
        out[mode] = (matrix, feeds, parts, campaign.fingerprint(z))
    return out


def exposure(frame, name):
    components, _ = local(frame, name)
    return 0.5 * (components["joint"] + components["volume"])


def effect(frame, name, params, db):
    d = daycode(frame.issue)
    result = {"physical": exposure(frame, name)}
    proof = {}
    for mode, (values, feeds, parts, digest) in sources(d).items():
        assert feeds.keys() == params[3].keys()
        next_inputs = {k: (params[3][k][0], p["tendency"]) for k, p in parts.items()}
        x = params[1] | {
            k: values[k] for k in ("channel", "channel_flux", "channel_loss")
        }
        applied = compose(db, name, (params[0], x, feeds, next_inputs, *params[4:]))
        result[mode + "_rolling"] = applied.base
        result[mode + "_physical"] = exposure(applied, name)
        proof[mode] = digest
    return result, proof


if __name__ == "__main__":
    review("regionalpoint", NAMES, effect)
