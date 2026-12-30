"""What if a reported value summarizes a trailing interval rather than one instant?"""

import numpy as np
from changesupply import BANDS, readings, run
from terms import prepare
from tidalreach import metrics


def kernels(width_s):
    """Samples from oldest to newest, with equal-step trapezoid widths."""
    if width_s != 900:
        raise ValueError("Only quarter-hourly water support has been reviewed")
    hour = np.array([0.5, 1.0, 1.0, 1.0, 0.5])
    age = 900 * np.arange(4, -1, -1)
    low = hour * np.exp(-age / 900)
    table = {
        "instant": np.array([0.0, 0.0, 0.0, 0.0, 1.0]),
        "quarter": np.array([0.0, 0.0, 0.0, 0.5, 0.5]),
        "hour": hour / hour.sum(),
        "lag": low / low.sum(),
    }
    for value in table.values():
        assert abs(value.sum() - 1) < 1e-15 and np.all(value >= 0)
    return table


def weighted(y, idx, kernel):
    # Exclude every sample before support. Do not synthesize pre-launch temperatures.
    assert idx.min() >= 4 and idx.max() < len(y)
    rows = idx[:, None] + np.arange(-4, 1)
    prediction = y[rows] @ kernel
    assert np.isfinite(prediction).all()
    return prediction


class Thermometer:
    name = "changeresponse"
    omissions = False

    def site(self, sets, baseline, idx, y, lead):
        raw, _ = readings(sets, "all")
        anchor = prepare(*sets[:3], allow_unverified_archive=True).original.anchor
        fields = np.vstack([np.full(raw.shape[1], anchor), raw])
        assert all(np.all(np.diff(q.reach.clock_s) == 900) for q in sets)
        reference_t = sets[0].reach.clock_s
        assert all(np.array_equal(q.reach.clock_s, reference_t) for q in sets)
        issue = sets[0].clock.issue
        assert all(x.clock.issue == issue for x in sets)
        # The solver array also contains the 672 samples of historical forcing.
        # Require one complete hour of forecast values at all five sample points.
        reference_t = reference_t[-fields.shape[1] :]
        assert reference_t[0] == issue + 900 and np.array_equal(
            reference_t[idx] - issue, lead
        )
        valid = lead > 3600
        assert np.all(reference_t[idx[valid] - 4] > issue)
        result = {}

        def evaluate(t, data, pred):
            stats = metrics(data, t, pred)
            return {b: [stats[b]["n"], *stats[b]["rmse"]] for b in BANDS}

        result["original"] = evaluate(lead, y, fields[:, idx])
        for b in BANDS:
            assert result["original"][b][0] == baseline["all"][b][0]
            np.testing.assert_allclose(
                result["original"][b][2:], baseline["all"][b][1:], atol=1e-9, rtol=0
            )
        for mode, k in kernels(900).items():
            pred = np.array([weighted(v, idx[valid], k) for v in fields])
            if mode == "instant":
                np.testing.assert_array_equal(pred, fields[:, idx[valid]])
            np.testing.assert_allclose(pred[0], anchor, atol=1e-10, rtol=0)
            result[mode] = evaluate(lead[valid], y[valid], pred)
        return result


if __name__ == "__main__":
    run([Thermometer()])
