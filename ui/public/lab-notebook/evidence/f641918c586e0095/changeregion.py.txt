"""Recompute each thermometer with one omitted forecast cell, retaining all observations."""

import json
from unittest.mock import patch

import changeforcing as full
import omission_trial
from history_lock import PRIOR, compare, each, predictions
from paired_point import member
from trial import Experiment, Forecast


def conditional(s, packet):
    result = {}
    for k, state in packet.items():
        y = member(state, True)
        assert not y.issued and y.missing_receipts and not y.fallback
        result[k] = Forecast(y.temperature_c, state.reach.water_c)
    return result


def run():
    trial = Experiment("changeregion", omission_trial.MODES, None)
    saved = trial.evidence = {"archive": PRIOR["archive"], "issues": {}}
    with patch.object(full, "experiment", omission_trial):
        for d, params, db, inputs in each():
            prior = PRIOR["issues"][d]
            assert (
                params[0]["issue"] == prior["issue"]
                and params[0]["extended"] == prior["receipt"]
            )
            assert inputs.keys() == prior["sites"].keys()
            drivers, metadata = full.expanded(d, params)
            entry = saved["issues"][d] = {
                "issue": prior["issue"],
                "receipt": prior["receipt"],
                "physics": metadata,
                "sites": {},
            }
            for name, (_, _, idx, truth, lead) in inputs.items():
                out = entry["sites"][name] = {}
                for h in (0, 4):
                    cutoff = str(h)
                    scenarios, controls = predictions(drivers, db, name, h)
                    compare(
                        prior["sites"][name][cutoff],
                        controls,
                        idx,
                        truth,
                        lead,
                        d + " " + name + " " + cutoff,
                    )
                    packet = full.loaded(drivers, name, h, db)
                    trial.simulate = lambda target, states=packet: conditional(
                        target, states
                    )
                    out[cutoff] = trial.compute(scenarios, controls, idx, truth, lead)
            print("checked", d, len(inputs))
    (full.STORE / "changeregion.json").write_text(
        json.dumps(saved, separators=(",", ":"), allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
