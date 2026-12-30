"""Recompute donor forecast inputs, surface exchange and local cycles under each dew treatment."""

import os
from functools import lru_cache
from pathlib import Path
from unittest.mock import patch

import numpy as np
from clockgrid import donor_inputs
from jointlag import effect as cycle
from moisture import daycode, solution
from moisture_runs import MODES, U, archive, change, cross
from networklag import SITES, setup
from records import ROOT, load
from scenes import compose
from sections import review
from targets import LAYOUT, campaign

TESTS = ("rolling", "joint", "volume")
VARIANTS = tuple(f"{m}_{k}" for m in MODES for k in TESTS)
PRIOR = load(ROOT / "jointlag.json")


@lru_cache(maxsize=1)
def sources(day):
    with patch.object(campaign, "LOCAL", Path(os.environ["WX"])):
        _meta, x, data = setup(day)
    prior = U / "extended" / (day + "-targets.npz")
    assert campaign.digest(prior) == PRIOR["issues"][day]["receipt"]
    with np.load(prior) as rows:
        reference = {k: rows[k] for k in ("channel", "channel_loss", "channel_flux")}
    case, packet, _, _ = cross.prepare(
        day, Path(os.environ["W"]), Path(os.environ["X"])
    )
    _, sky, _, _ = archive(day)
    ids = [list(LAYOUT).index("cdec:" + s) for s in campaign.TARGETS]
    cases = {}
    n = len(x["times"])
    idx = np.searchsorted(case[-1], data["clock"])
    np.testing.assert_array_equal(case[-1][idx], data["clock"])
    for mode in ("original", *MODES):
        if mode == "original":
            matrix = reference
            proposed = packet
        else:
            matrix, details = solution(day, mode)
            proposed, receipt = change(day, mode, case[3], packet, sky)
            assert all(details[k] == v for k, v in receipt.items())
        _, _, air = cross.inputs(case, proposed, "C")
        fields = np.column_stack(
            [getattr(air, key)[idx] for key in ("air", "dew", "wind", "sun", "cloud")]
        )
        np.testing.assert_allclose(fields[:672], data["air"][:672], rtol=0, atol=1e-12)
        np.testing.assert_allclose(
            fields[:, [0, 2, 3, 4]], data["air"][:, [0, 2, 3, 4]], rtol=0, atol=1e-12
        )
        y = matrix["channel"][:n, ids]
        deriv = matrix["channel_loss"][:n, ids]
        net = np.array([air.flux(i, v) for i, v in zip(idx[672:], y, strict=True)])
        np.testing.assert_allclose(
            net, matrix["channel_flux"][:n, ids], atol=1e-10, rtol=0
        )
        if mode == "original":
            np.testing.assert_allclose(fields, data["air"], rtol=0, atol=1e-12)
            np.testing.assert_array_equal(y, x["temperature"])
            np.testing.assert_array_equal(deriv, x["derivative"])
        amended = {
            **x,
            "temperature": y,
            "derivative": deriv,
            "remaining": campaign.survival(deriv, x["depth"]),
        }
        donor = {
            **data,
            "air": fields,
            "base": y[:, [campaign.TARGETS.index(s) for s in SITES]],
        }
        eligible, terms = donor_inputs(amended, donor, 0)
        cases[mode] = (matrix, eligible, terms, campaign.fingerprint(fields))
    return cases


def effect(frame, name, params, db):
    day = daycode(frame.issue)
    PRIOR["issues"][day]["sites"][name]["scores"]["band"]["all"]
    predictions = {}
    checks = {}
    for mode, (matrix, eligible, terms, receipt) in sources(day).items():
        assert sorted(eligible) == sorted(params[3])
        feeds = {k: (params[3][k][0], v["tendency"]) for k, v in terms.items()}
        updated = params[1] | {
            key: matrix[key] for key in ("channel", "channel_loss", "channel_flux")
        }
        new = compose(db, name, (params[0], updated, eligible, feeds, *params[4:]))
        if mode == "original":
            np.testing.assert_allclose(new.base, frame.base, atol=1e-10, rtol=0)
            a, _ = cycle(new, name)
            b, _ = cycle(frame, name)
            for key in TESTS[1:]:
                np.testing.assert_allclose(a[key], b[key], atol=1e-10, rtol=0)
            continue
        corrected, _diagnostics = cycle(new, name)
        predictions[f"{mode}_rolling"] = new.base
        for key in TESTS[1:]:
            predictions[f"{mode}_{key}"] = corrected[key]
        checks[mode] = receipt
    return predictions, checks


if __name__ == "__main__":
    review("moistpoint", VARIANTS, effect)
