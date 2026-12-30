"""Compare the same fixed sensor offsets in the initial history and verification."""

import os
from dataclasses import replace
from itertools import product
from pathlib import Path
from unittest.mock import patch

import numpy as np
from clockgrid import donor_inputs
from clockset import projected
from jointclock import donors
from jointlag import effect
from networklag import SITES, setup
from records import ROOT, load
from scenes import compose
from targets import LAYOUT, U, campaign, each

CASES = np.array(list(product((0, 1), repeat=6)))
DELTA = np.array([-0.1, 0.1])
PRIOR = load(ROOT / "physicalclock.json")
GROUPS = load(ROOT.parent / "heat216_residence_20261230" / "thermblocks.json")
PERIODS = ("all", "days_8_14")
CHANNELS = [LAYOUT["cdec:" + s]["channel"] for s in SITES]


def shifted(d, lag, frame, data):
    cut = frame["history"][-1] - lag * 3600
    measured = np.where(frame["history"][:, None] <= cut, frame["observed"], np.nan)

    def rerun(v):
        _, parts = donor_inputs(frame | {"observed": v}, data, lag)
        return {k: w["tendency"] for k, w in parts.items()}

    traces = [rerun(measured + v) for v in DELTA]
    signs = np.arange(6) % 2
    test = measured.copy()
    for j, s in enumerate(SITES):
        test[:, campaign.TARGETS.index(s)] += DELTA[signs[j]]
    mixed = rerun(test)
    assert traces[0].keys() == traces[1].keys() == mixed.keys()
    result = {}
    for key, v in mixed.items():
        i = CHANNELS.index(key)
        np.testing.assert_allclose(v, traces[signs[i]][key], atol=1e-10, rtol=0)
        result[key] = np.array([a[key] for a in traces])[CASES[:, i]]
    return result


def draw(frame, name, control, peer, index, y, lead, record):
    target = LAYOUT[name]["channel"]
    curves = [x for k, x in peer.items() if k != target]
    steps = np.median(curves, axis=0)
    decay = np.cumprod(np.r_[1.0, frame.response[1:]])
    assert min(decay) > 0
    trend = np.zeros((len(CASES), len(decay)))
    trend[:, 1:] = np.cumsum(steps / decay[None, 1:], axis=1) * decay[None, 1:]
    physical = 0.5 * (control["joint"] + control["volume"])
    for v in DELTA:
        shifted = replace(frame, observed=frame.observed + v, anchor=frame.anchor + v)
        test, _ = effect(shifted, name)
        np.testing.assert_allclose(
            0.5 * (test["joint"] + test["volume"]),
            physical + frame.damping * v,
            atol=1e-9,
            rtol=0,
        )
    source = (trend - frame.trend) * frame.damping
    levels = (
        [DELTA[CASES[:, CHANNELS.index(target)]]]
        if target in CHANNELS
        else [np.full(len(CASES), v) for v in DELTA]
    )
    out = {}
    for kind, valid in zip(PERIODS, (lead > 0, lead > 168 * 3600), strict=True):
        take = index[valid]
        measured = y[valid]
        base = np.array(
            [control["channel"], control["hold"], control["rolling"], physical]
        )[:, take]
        rms = lambda x: np.sqrt(np.mean(x**2, axis=-1))
        np.testing.assert_allclose(
            rms(base - measured), record["all"][kind][1:], rtol=0, atol=1e-9
        )
        terms = []
        for shift in levels:
            target_change = shift[:, None]
            fall = source[:, take] + (frame.damping[take] - 1) * target_change
            candidate = rms(base[3] - measured + fall)
            before = rms(base[2] - measured + fall)
            channel = rms(base[0] - measured - target_change)
            hold = rms(base[1] - measured)
            terms.append(
                np.array([candidate - before, candidate - channel, candidate - hold])
            )
        out[kind] = np.asarray(terms)
    return out


def report(results, ids):
    active = [{k: v for k, v in q.items() if k in ids} for q in results.values()]
    dates = [r for r in active if r]
    summary = {}
    for kind in PERIODS:
        contribution = {}
        for row in dates:
            for site, z in row.items():
                term = z[kind] / (len(dates) * len(row))
                contribution[site] = term + contribution.get(site, 0)
        low = sum(np.min(x, axis=0) for x in contribution.values())
        high = sum(np.max(x, axis=0) for x in contribution.values())
        summary[kind] = {
            "paired_sites": len(contribution),
            "starts": len(dates),
            "min": low.tolist(),
            "max": high.tolist(),
        }
    return summary


def run():
    clocks = {"0": {}, "4": {}}
    for day, params, db, source in each():
        with patch.object(campaign, "LOCAL", Path(os.environ["WX"])):
            _, x, data = setup(day)
        for lag in (0, 4):
            h = str(lag)
            clock, feeds = donors(day, params, lag)
            variants = shifted(day, lag, x, data)
            assert variants.keys() == feeds.keys()
            today = {}
            for name, (_, _, index, y, lead) in source.items():
                frame, control = projected(
                    compose(db, name, params), name, clock, feeds
                )
                prior = PRIOR["issues"][day]["sites"][name][h]
                today[name] = draw(
                    frame, name, control, variants, index, y, lead, prior
                )
            clocks[h][day] = today
    groups = {
        g: ["cdec:" + s for s in GROUPS[g]["sites"]]
        for g in ("earlier", "additional", "fixed")
    }
    union = set(groups["earlier"] + groups["additional"])
    groups.update(
        {k: [k] for row in clocks["0"].values() for k in row if k not in union}
    )
    raw = {
        "archive": campaign.ARCHIVE,
        "order": list(SITES),
        "compared": ["rolling", "channel", "hold"],
        "clocks": {
            h: {k: report(data, sites) for k, sites in groups.items()}
            for h, data in clocks.items()
        },
    }
    campaign.save(U / "physicalbias.json", raw)


if __name__ == "__main__":
    run()
