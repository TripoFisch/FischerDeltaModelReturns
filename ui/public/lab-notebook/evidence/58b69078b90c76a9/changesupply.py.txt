"""Paired delivery and donor-removal tests using exact registered solver outputs."""

import json
from dataclasses import replace
from pathlib import Path

import numpy as np
from changeforcing import STORE, expanded, loaded
from history_lock import PRIOR, each, raw_cases
from paired_point import member, pair
from pairshadow import LAYOUT, OMIT
from records import load
from tidalreach import metrics

PROOF = load(Path(__file__).with_name("changeforcing.json"))
BANDS = ("all", "changes", "days_8_14")


def remove(entered, exclude):
    return replace(
        entered, sources=tuple(x for x in entered.sources if x.channel != exclude)
    )


def readings(sets, k):
    skip = None if k == "all" else LAYOUT["cdec:" + k]["channel"]
    a, b, c, d = (remove(x, skip) for x in sets)
    src = member(a, True)
    ref = pair(b, c, allow_unverified_archive=True)
    y = member(d, True)
    assert (
        y.fallback == src.fallback == ref.regional.fallback == ref.difference.fallback
    )
    assert all(
        not r.issued and r.missing_receipts
        for r in (y, src, ref.regional, ref.difference)
    )
    return np.array(
        [src.temperature_c, ref.temperature_c, y.temperature_c]
    ), y.channels_used


def evaluate(sets, reference, idx, y, lead, omitted):
    out = {}
    for key in OMIT if omitted else ["all"]:
        p, n = readings(sets, key)
        result = metrics(y, lead, p[:, idx])
        row = {"available": n}
        for b in BANDS:
            r = result[b]
            row[b] = [r["n"], *r["rmse"]]
            if key == "all":
                assert r["n"] == reference[b][0]
                np.testing.assert_allclose(
                    r["rmse"], [reference[b][i] for i in (4, 6, 7)], rtol=0, atol=1e-9
                )
        out[key] = row
    return out


class Supply:
    name = "changesupply"
    omissions = True

    def site(self, sets, baseline, *_):
        return baseline


def run(studies):
    raw = {job.name: {"archive": PRIOR["archive"], "issues": {}} for job in studies}
    omissions = any(job.omissions for job in studies)
    for day, params, db, inputs in each():
        sched, ledger = expanded(day, params)
        control = PROOF["issues"][day]
        assert ledger == control["physics"] and inputs.keys() == control["sites"].keys()
        for batch in raw.values():
            batch["issues"][day] = {
                "issue": params[0]["issue"],
                "receipt": params[0]["extended"],
                "sites": {},
            }
        for name, (_, _, idx, y, lead) in inputs.items():
            for h in (0, 4):
                sets = (
                    *raw_cases(sched, db, name, h),
                    loaded(sched, name, h, db)["serial_mean"],
                )
                baseline = evaluate(
                    sets, control["sites"][name][str(h)], idx, y, lead, omissions
                )
                for job in studies:
                    group = raw[job.name]["issues"][day]["sites"]
                    group.setdefault(name, {})[str(h)] = job.site(
                        sets, baseline, idx, y, lead
                    )
        print(day, "checked", flush=True)
    for tag, report in raw.items():
        (STORE / (tag + ".json")).write_text(
            json.dumps(report, separators=(",", ":"), allow_nan=False) + "\n"
        )


if __name__ == "__main__":
    run([Supply()])
