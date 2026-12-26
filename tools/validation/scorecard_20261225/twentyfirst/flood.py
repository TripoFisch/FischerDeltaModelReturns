"""Use the existing 2011 flood replay, adding two daily outlet checks."""

from unittest.mock import patch

import numpy as np
import spillway
from fdmr_plugins import open_network as op
from replay import DAY, outlets, paired, readout, samples
from sections import ARMS, DATA, FT, rows


def daily():
    series = {sid: {} for sid in ARMS}
    estimates = set()
    for sid in ARMS:
        for x in rows(DATA / "usgs" / f"{sid}.json", sid):
            if (x["statistic_id"], x["parameter_code"], x["unit_of_measure"]) != (
                "00003",
                "00060",
                "ft^3/s",
            ):
                raise ValueError(sid)
            if (
                not x["time"].startswith("2011-05-")
                or not x["value"]
                or x["approval_status"] != "Approved"
            ):
                continue
            day = spillway.local(x["time"][5:])
            if x["qualifier"]:
                if x["qualifier"] != ["ESTIMATED"]:
                    continue
                estimates.add(day)
            series[sid][day] = float(x["value"]) * FT**3
    return series, estimates


def stress(built, steady):
    series, _ = spillway.load()
    obs, estimates = daily()
    capture = {}
    simulate = op.simulate

    def record(d):
        result = simulate(d)
        pred, peak = outlets(d, built, result)
        times = result["times"]
        days = np.arange(spillway.local("05-01"), spillway.local("06-01"), DAY)
        model = {
            k: {
                day: float(q[(times > day) & (times <= day + DAY)].mean())
                for day in days
            }
            for k, q in pred.items()
        }
        dates = sorted(set(days).intersection(*(s.keys() for s in obs.values())))
        clean = [t for t in dates if t not in estimates]
        opening = spillway.local("05-14")
        capture["max_residual"] = peak
        for key, t in [
            ("may", clean),
            ("before", [d for d in clean if d < opening]),
            ("from_opening", [d for d in clean if d >= opening]),
            ("including_estimates", dates),
        ]:
            capture[key] = readout(
                {
                    name: samples(a, b)
                    for name, a, b in zip(
                        ["wax", "morgan", "total", "share_pp"],
                        paired(obs, t, True),
                        paired(model, t, True),
                        strict=True,
                    )
                }
            )
        # Check the independent main stem to within numerical roundoff.
        capture["main"] = result["end_q"][:, :10].copy()
        capture["gate"] = result["gate_q"]
        capture["lake"] = result["stations"][spillway.LAKE]
        return result

    def reshape(cfg, net):
        net.update(built)
        cfg["network"].pop("steady_from", None)
        if steady:
            cfg["network"]["steady_from"] = "simmesport"

    with patch.object(op, "simulate", side_effect=record):
        result = spillway.run(series, reshape, kind="crests")
    capture["peak_gate_m3s"] = result["peak_m3s"]
    return capture


def compare(control, candidate):
    match = {}
    for name in ["main", "gate", "lake"]:
        a, b = control.pop(name), candidate.pop(name)
        match[name] = float(np.max(np.abs(a - b)))
    return dict(control=control, candidate=candidate, maximum_absolute_change=match)
