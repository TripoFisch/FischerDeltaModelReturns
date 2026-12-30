"""A station's largest measured day-to-day shift, paired at the original clocks."""

import numpy as np
from changesupply import BANDS, readings, run
from tidalreach import metrics, pairs


def transitions(y, lead, prediction):
    first, last = pairs(lead)
    t = lead[last]
    assert np.all(t - lead[first] == 86400)
    errors = np.vstack([y, prediction])
    shifts = errors[:, last] - errors[:, first]
    # One vote per occupied hour, then one vote per supported day.
    hour = (t - 1) // 3600
    days = hour // 24
    valid = []
    for d in range(1, 14):
        hours = np.unique(hour[days == d])
        if len(hours) < 18:
            continue
        means = np.stack([shifts[:, hour == h].mean(axis=1) for h in hours])
        valid.append((d + 1, len(hours), int(np.sum(days == d)), means.mean(axis=0)))
    if len(valid) < 7:
        return None
    day = np.array([v[0] for v in valid])
    exposure = np.stack([v[-1] for v in valid])
    indices = np.argmax(abs(exposure), axis=0)
    peak = exposure[indices, np.arange(exposure.shape[1])]
    measured = peak[0]
    assert peak[1] == 0
    peak_day = day[indices[0]]
    observed_day = exposure[indices[0], 1:]
    offset = abs(day[indices[2:]] - peak_day)
    # A constant prediction has a zero amplitude but no meaningful peak date.
    return {
        "support": [v[:3] for v in valid],
        "observed_day": int(peak_day),
        "type": int(np.sign(measured)),
        "largest": float(abs(measured)),
        "predicted_day": day[indices[2:]].tolist(),
        "coincident": abs(observed_day - measured).tolist(),
        "magnitude": abs(abs(peak[1:]) - abs(measured)).tolist(),
        "sign": ((np.sign(observed_day) == np.sign(measured)) & (measured != 0))
        .astype(int)
        .tolist(),
        "timing": offset.tolist(),
        "within": (offset <= 1).astype(int).tolist(),
    }


class Peaks:
    name = "changepeaks"
    omissions = False

    def site(self, sets, baseline, idx, y, lead):
        group, _ = readings(sets, "all")
        # Only differences matter. Holding a constant gives zero change exactly.
        series = np.vstack([np.zeros(group.shape[1]), group, sets[-1].reach.water_c])[
            :, idx
        ]
        valid = metrics(y, lead, series)
        rows = {b: [valid[b]["n"], *valid[b]["rmse"][1:]] for b in BANDS}
        assert rows["changes"][0] == baseline["all"]["changes"][0]
        return {"reference": rows, "event": transitions(y, lead, series)}


if __name__ == "__main__":
    run([Peaks()])
