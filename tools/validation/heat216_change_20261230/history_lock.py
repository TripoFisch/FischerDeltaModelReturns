"""Rebuild only the allowed launch clocks and verify every paired summary first."""

import json
import os
from pathlib import Path

import numpy as np
from clockset import projected
from paired_point import Scenario
from pairedair import rebuild
from physicalshadow import ingredients
from records import ROOT, load
from scenes import compose
from targets import campaign, each
from terms import prepare
from tidalreach import metrics

SCRATCH = Path(os.environ["K"])
PRIOR = load(ROOT / "pairshadow.json")
DRIVERS = ("original", "regional", "difference")
SCORES = ("all", "day_one", "days_8_14", "changes", "day_14")


def raw_cases(schedules, db, name, h):
    assembled = []
    for key in DRIVERS:
        params, timing = schedules[key]
        state = compose(db, name, params)
        t, r, src = ingredients(state, name, *timing[h])
        assembled.append(Scenario(t, r, tuple(src)))
    return assembled


def predictions(schedules, db, name, h):
    args = raw_cases(schedules, db, name, h)
    z = prepare(*args, allow_unverified_archive=True)
    first = schedules["original"]
    baseline, _ = projected(compose(db, name, first[0]), name, *first[1][h])
    controls = {
        "water": z.original.water,
        "hold": np.full(len(z.paired), z.original.anchor),
        "rolling": baseline.base,
        "physical": z.original.forecast,
        "matched": z.matched,
        "pair": z.paired,
    }
    assert list(controls) == PRIOR["methods"]
    return z, controls


def compare(reference, controls, idx, y, lead, study):
    data = np.array(list(controls.values()), float)
    score = metrics(y, lead, data[:, idx])
    for key in SCORES:
        control = reference["band"][key]
        if not control:
            assert key == "day_14" and not score[key]
            continue
        assert score[key]["n"] == control[0]
        np.testing.assert_allclose(
            score[key]["rmse"],
            control[1:],
            rtol=0,
            atol=1e-8,
            err_msg=study + " " + key,
        )
    return {
        key: [s["n"], *s["rmse"]] if s else None
        for key, s in score.items()
        if key in SCORES
    }


def run(studies):
    for study in studies:
        study.evidence = {"archive": campaign.ARCHIVE, "issues": {}}
        assert campaign.ARCHIVE == PRIOR["archive"]
    for d, params, db, inputs in each():
        former = PRIOR["issues"][d]
        assert (
            params[0]["issue"] == former["issue"]
            and params[0]["extended"] == former["receipt"]
        )
        assert inputs.keys() == former["sites"].keys()
        schedules = rebuild(d, params)
        for study in studies:
            study.evidence["issues"][d] = {
                "issue": former["issue"],
                "receipt": former["receipt"],
                "sites": {},
            }
        for name, (_, _, idx, y, lead) in inputs.items():
            for h in (0, 4):
                s = str(h)
                ref = former["sites"][name][s]
                z, controls = predictions(schedules, db, name, h)
                compare(ref, controls, idx, y, lead, d + " " + name + " " + s)
                for study in studies:
                    row = study.compute(z, controls, idx, y, lead)
                    study.evidence["issues"][d]["sites"].setdefault(name, {})[s] = row
        print("verified", d, len(inputs), flush=True)
    for study in studies:
        assert study.evidence["issues"].keys() == PRIOR["issues"].keys()
        file = SCRATCH / (study.name + ".json")
        file.write_text(
            json.dumps(study.evidence, separators=(",", ":"), allow_nan=False) + "\n"
        )
