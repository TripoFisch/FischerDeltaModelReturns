"""Use the same forcing for the receiving reach, each donor and unadjusted water."""

import json
import os
from pathlib import Path
from unittest.mock import patch

import air_trial as experiment
import moisture
import regionalpoint as rp
from history_lock import PRIOR, compare, each, predictions, rebuild
from paired_point import Scenario, member, pair
from physicalshadow import ingredients
from scenes import compose
from trial import Experiment, Forecast

STORE = Path(os.environ["K"])
MODES = (*experiment.MODES, "serial_pair")


def expanded(day, params):
    # Regional and prior difference solutions come from read-only archived inputs.
    def solution(d, k):
        if k in experiment.MODES:
            with patch.object(moisture, "U", STORE):
                return moisture.solution(d, k)
        return moisture.solution(d, k)

    def weather(d, k, *args):
        if k in experiment.MODES:
            return experiment.package(d, k, *args)
        return experiment.regional.replace_air(d, k, *args)

    modes = ("regional", "difference", *experiment.MODES)
    evidence = {k: solution(day, k)[1] for k in modes}
    assert all(
        evidence[k] == rp.REF["issues"][day]["physics"][k]
        for k in ("regional", "difference")
    )
    proof = {"issues": {day: {"physics": evidence}}}
    with (
        patch.object(rp, "solution", solution),
        patch.object(rp, "replace_air", weather),
        patch.object(rp, "MODES", modes),
        patch.object(rp, "REF", proof),
    ):
        return rebuild(day, params), evidence


def loaded(schedules, name, h, db):
    packet = {}
    for m in experiment.MODES:
        params, clocks = schedules[m]
        t, r, z = ingredients(compose(db, name, params), name, *clocks[h])
        packet[m] = Scenario(t, r, tuple(z))
    return packet


def corrected(s, packet):
    out = {}
    for k, state in packet.items():
        changed = member(state, True)
        assert not changed.issued and changed.missing_receipts and not changed.fallback
        out[k] = Forecast(changed.temperature_c, state.reach.water_c)
    paired = pair(s.regional.state, packet["serial"], allow_unverified_archive=True)
    assert not paired.issued
    out["serial_pair"] = Forecast(paired.temperature_c, paired.matched_water_c)
    return out


def run():
    trial = Experiment("changeforcing", MODES, None)
    saved = trial.evidence = {"archive": PRIOR["archive"], "issues": {}}
    for d, params, db, inputs in each():
        prior = PRIOR["issues"][d]
        assert (
            params[0]["issue"] == prior["issue"]
            and params[0]["extended"] == prior["receipt"]
        )
        assert inputs.keys() == prior["sites"].keys()
        all_drivers, metadata = expanded(d, params)
        entry = saved["issues"][d] = {
            "issue": prior["issue"],
            "receipt": prior["receipt"],
            "physics": metadata,
            "sites": {},
        }
        for name, (_, _, idx, y, lead) in inputs.items():
            out = entry["sites"][name] = {}
            for h in (0, 4):
                s = str(h)
                z, controls = predictions(all_drivers, db, name, h)
                compare(
                    prior["sites"][name][s],
                    controls,
                    idx,
                    y,
                    lead,
                    d + " " + name + " " + s,
                )
                packet = loaded(all_drivers, name, h, db)
                trial.simulate = lambda target, states=packet: corrected(target, states)
                out[s] = trial.compute(z, controls, idx, y, lead)
        print("verified", d, len(inputs), flush=True)
    (STORE / "changeforcing.json").write_text(
        json.dumps(saved, separators=(",", ":"), allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
