"""Evaluate entire matched river windows and separate informative overflow hours."""

import sys
from unittest.mock import patch

import numpy as np
import score_rain
from archive_rain import iso
from predict_rain import arrays

from forecast_route import assemble, calibration
from route_gauges import days, launch, observations
from route_inputs import CACHE, DATES, GAUGES, native, rain, rain_dates, read, save

POINTS = GAUGES[5:8]


def run(group):
    if group == "test":
        from lock_route import verify

        verify()
    assert "late_rain" not in sys.modules
    observations_h, _ = observations(group)
    daily = days(observations_h)
    params = calibration()
    if group == "dev":
        save("winter-fit", params[3]["winter"])
    else:
        assert params[3]["winter"] == read("winter-fit")
    data = []
    intervals = []
    targets = []
    bypass = []
    metadata = {}
    budgets = {}
    for day in DATES[group]:
        h, x, y, lag = launch(day, observations_h, daily)
        inputs = {}
        details = {
            "last_lag": lag,
            "observed_days": np.isfinite(y[:, 5:]).sum(0).tolist(),
        }
        for kind in ("hefs", "det"):
            inputs[kind], details[kind] = native(day, group, kind)
        precip = None
        if day in rain_dates(group):
            receipt, details["weather"] = rain(day, group)
            if receipt is not None:
                precip = receipt[0]
        metadata[day] = details
        good = (
            np.isfinite(h[-14:, :8]).all()
            and np.isfinite(x[:8]).all()
            and inputs["hefs"] is not None
        )
        targets.append(y[:, 5:8])
        if not good:
            details["skip"] = (
                "missing launch observation, 14-day history or NOAA source"
            )
            data.append({})
            intervals.append({})
            continue
        f, b, v = assemble(h, x, params, day, inputs, precip)
        budgets[day] = v
        d = iso(day).date()
        latest = iso(day).replace(tzinfo=None, hour=2)
        censored = {t: w for t, w in observations_h.items() if t <= latest}
        # Remove the entire partial day from the previous-day means.
        previous = {t: w for t, w in daily.items() if t < d}
        prior, now, empty, _ = launch(day, censored, previous)
        assert np.isnan(empty).all()
        a, c, w = assemble(prior, now, params, day, inputs, precip)
        assert v == w
        for k, z in (f | b).items():
            assert np.array_equal(z, (a | c)[k], equal_nan=True)
        details["matched_after_deleting_later_readings"] = len(f) + len(b)
        for i in range(3):
            z = inputs["hefs"][20:, 3 + i].reshape(14, 24, -1).mean((1, 2))
            for j in range(14):
                if not np.isfinite(y[j, i + 8]) or not np.isfinite(z[j]):
                    continue
                bypass.append(
                    (day, j + 1, GAUGES[i + 8], float(y[j, i + 8]), float(z[j]))
                )
        data.append(f)
        intervals.append(b)
    q = {key: arrays(data, key, (14, 3)) for key in sorted(set().union(*data))}
    q.update(
        {
            "range-" + key: arrays(intervals, key, (2, 14, 3))
            for key in sorted(set().union(*intervals))
        }
    )
    q["observed"] = np.array(targets)
    save("support-" + group, metadata)
    save("volumes-" + group, budgets)
    summary = {}
    for site in GAUGES[8:]:
        z = np.array([pair[-2:] for pair in bypass if pair[2] == site])
        summary[site] = {"n": len(z)}
        if len(z):
            e = z[:, 1] - z[:, 0]
            summary[site].update(
                mae=float(np.abs(e).mean()),
                bias=float(e.mean()),
                rmse=float(np.sqrt((e * e).mean())),
            )
    save("weir-" + group, summary)
    np.savez_compressed(CACHE / (group + ".npz"), **q)
    return q


def coverage(bounds, observed, common, threshold):
    # The previous scorer allocates four columns. The fourth is masked on every
    # day, outside the list of gauges and cannot enter a pooled statistic.
    def fourth(a, fill):
        return np.pad(a, [(0, 0)] * (a.ndim - 1) + [(0, 1)], constant_values=fill)

    extended = {k: fourth(v, np.nan) for k, v in bounds.items()}
    return score_rain.bounds(
        extended,
        fourth(observed, np.nan),
        fourth(common, False),
        fourth(threshold, np.inf),
    )


def score(group, q):
    y = q.pop("observed")
    bounds = {k: q.pop(k) for k in list(q) if k.startswith("range-")}
    threshold = np.array(read("lag-fit")["q95"])
    events = {}
    for j, day in enumerate(DATES[group]):
        events[day] = {}
        for k, v in ({"truth": y} | q).items():
            m = v[j]
            if np.isfinite(m).all():
                events[day][k] = {
                    "peak": m.max(0).tolist(),
                    "days": (m.argmax(0) + 1).tolist(),
                    "volume_Mm3": (m.sum(0) * 0.0864).tolist(),
                }
    save("peaks-" + group, events)
    for subset in ("full", "rain"):
        allcases = [k for k in q if k.startswith(("hold-", "mean-", "anchor"))]
        weather = [
            k
            for k in q
            if k.startswith(("local-", "motion-"))
            or k in ("mix", "half", "stage", "soilstage", "agree")
        ]
        for window in ("14", "9"):
            labels = ["hold", "prior", "mean", "median"] + (
                ["det"] if window == "9" else []
            )
            if "det" not in q and window == "9":
                continue
            tests = allcases + (weather if subset == "rain" else [])
            common = np.isfinite(y)
            for key in labels + tests:
                common &= np.isfinite(q[key])
            if subset == "rain":
                common &= np.array([d in rain_dates(group) for d in DATES[group]])[
                    :, None, None
                ]
            if window == "9":
                common[:, 9:] = False
            rows = {}
            clean = np.zeros_like(common)
            with patch.object(score_rain, "IDS", POINTS):
                for key in labels + tests:
                    if key not in q:
                        continue
                    p = score_rain.point(q[key], y, common, threshold, clean)
                    # CDEC flags are retained in the separate clock report.
                    p.pop("no_estimates")
                    rows[key] = p
                audit = {}
                for key in tests:
                    references = list(labels)
                    if subset == "rain" and key in weather:
                        references += ["local-direct-linear", "motion-fitted"]
                    if key.startswith("mean-"):
                        references += ["mean-fitted"]
                    if key.startswith("motion-winter-"):
                        references += ["local-growing-tank"]
                    if key == "agree":
                        references += ["stage", "soilstage"]
                    audit[key] = {
                        k: score_rain.gate(rows[key], rows[k], window == "14")
                        for k in references
                        if k != key
                    }
                if window == "14" and subset == "rain":
                    save(
                        "coverage-" + group,
                        coverage(bounds, y, common, threshold),
                    )
            save(
                f"score-{group}-{subset}-{window}", {"points": rows, "failures": audit}
            )
    print(group, len(q), "point cases", len(bounds), "range cases")


if __name__ == "__main__":
    group = sys.argv[1]
    scores = run(group)
    score(group, scores)
