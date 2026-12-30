"""Match each thermometer correction with water from the identical forcing."""

from unittest.mock import patch

import numpy as np
import regionalpoint as rp
from clockset import projected
from jointclock import donors
from scenes import compose
from targets import U, campaign, each
from tidalreach import metrics

SCORES = ("all", "day_one", "days_8_14", "changes")
BASE = ("hold", "channel", "rolling", "physical")
KINDS = ("channel", "rolling", "physical")
NAMES = (*BASE, *(m + "_" + k for m in rp.MODES for k in KINDS))


def rebuild(day, params):
    # Recompute the delayed branch against precisely the same meteorology as fresh.
    generator = rp.donor_inputs
    later = []

    def clocks(matrix, history, h):
        assert h == 0
        later.append(generator(matrix, history, 4))
        return generator(matrix, history, 0)

    with patch.object(rp, "donor_inputs", clocks):
        forecasts = rp.sources.__wrapped__(day)
    assert len(later) == len(forecasts)
    delivered = {h: donors(day, params, h) for h in (0, 4)}
    schedules = {}
    for (label, (values, fresh, parts, receipt)), (_, delay) in zip(
        forecasts.items(), later, strict=True
    ):
        packet = params[1] | {
            k: values[k] for k in ("channel", "channel_flux", "channel_loss")
        }
        claims = {}
        for h, subset in ((0, parts), (4, delay)):
            clock, prior = delivered[h]
            assert subset.keys() == prior.keys()
            evidence = {k: (prior[k][0], q["tendency"]) for k, q in subset.items()}
            claims[h] = (clock, evidence)
        active = (params[0], packet, fresh, claims[0][1], *params[4:])
        schedules[label] = active, claims
    return {"original": (params, delivered), **schedules}


def candidates(name, db, schedules):
    output = {"0": {}, "4": {}}
    for mode, (params, claims) in schedules.items():
        untouched = compose(db, name, params)
        for h, (clock, feeds) in claims.items():
            _r, curves = projected(untouched, name, clock, feeds)
            physical = 0.5 * (curves["joint"] + curves["volume"])
            cases = output[str(h)]
            if mode == "original":
                cases["hold"] = curves["hold"]
            else:
                np.testing.assert_array_equal(curves["hold"], cases["hold"])
            prefix = "" if mode == "original" else mode + "_"
            cases[prefix + "channel"] = curves["channel"]
            cases[prefix + "rolling"] = curves["rolling"]
            cases[prefix + "physical"] = physical
            if h == 0:
                np.testing.assert_allclose(
                    curves["rolling"], untouched.base, rtol=0, atol=1e-10
                )
    return output


def score(y, index, lead, table, names):
    assert tuple(table) == tuple(names)
    all_values = np.array(list(table.values()))
    assert np.isfinite(all_values).all()
    result = metrics(y, lead, all_values[:, index])
    return {k: [result[k]["n"], *result[k]["rmse"]] for k in SCORES}


def run(study="pairedair", names=NAMES, modify=None):
    result = {"archive": campaign.ARCHIVE, "methods": names, "issues": {}}
    for d, params, db, source in each():
        schedules = rebuild(d, params)
        report = {}
        for name, (_, _, idx, y, lead) in source.items():
            pair = candidates(name, db, schedules)
            report[name] = {}
            for h, values in pair.items():
                if modify:
                    values = modify(d, params[-1], values)
                report[name][h] = score(y, idx, lead, values, names)
        result["issues"][d] = {
            "receipt": params[0]["extended"],
            "issue": params[0]["issue"],
            "sites": report,
        }
    campaign.save(U / (study + ".json"), result)


if __name__ == "__main__":
    run()
