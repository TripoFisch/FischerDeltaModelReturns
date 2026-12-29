"""Capture the Bay runner's fallback vector just before field prediction."""

from pathlib import Path
from unittest.mock import patch

import account as a
import numpy as np
from fdmr_runner import bay

import dto
import issuance as u
import recession as r

TAGS = ("hold", "latest", "ensemble")  # Here 'hold' means the runner's weekly fallback.


class StopBeforeFit(Exception):
    pass


class Probe:
    has_wind = False

    def __init__(self, launch, history):
        self.last = launch + 47 * bay.HOUR
        self.end = launch + 14 * bay.DAY
        self.history = history
        self.read = 0

    def series(self, path, inputs, start, stop):
        assert path == "mock" and inputs == dto.forecast_input()[0]
        assert stop == self.last and start == stop - 30 * bay.DAY
        allowed = [(t, q) for t, q in self.history if start - 2 * bay.DAY <= t <= stop]
        assert len(allowed) >= 7
        self.read += 1
        return allowed, allowed[-1][0] + bay.DAY

    def predict(self, t, q, w):
        assert w is None and self.read == 1
        assert len(t) == 289 and np.array_equal(
            t, np.arange(self.last, self.end, bay.HOUR)
        )
        assert q.shape == t.shape and np.isfinite(q).all()
        self.value = q
        raise StopBeforeFit

    def run(self):
        cfg = {"extension": {"outflow": dto.forecast_input()[0]}}
        with patch.object(bay, "daily_outflow", side_effect=self.series):
            try:
                bay.extension_hours(
                    cfg,
                    self,
                    {self.last: None},
                    self.last,
                    self.end,
                    "mock",
                    None,
                    None,
                    {},
                )
            except StopBeforeFit:
                return self.value
        raise AssertionError("surrogate fit never received the runner's vector")


def fallback(dates, days, x, launch, history):
    midnight = np.array([a.midnight(d, a.CLOCKS["fixed_pst"]) for d in dates])
    all_rows = np.empty((len(u.DELAYS), len(launch)))
    discrepancies = []
    for i, delay in enumerate(u.DELAYS):
        for j, k in enumerate(launch):
            eligible = k - delay - 1
            assert days[eligible] == history[i, j, 0]
            stop = eligible + 1
            past = list(
                zip(midnight[stop - 28 : stop], x[stop - 28 : stop], strict=True)
            )
            values = Probe(midnight[k], past).run()
            assert np.all(values == values[0])
            expected = sum(x[stop - 7 : stop]) / 7.0
            discrepancies.append(np.max(abs(values - expected)))
            all_rows[i, j] = values[0]
    assert max(discrepancies) < 1.0e-9
    info = {
        "calls": all_rows.size,
        "comparisons": 289 * all_rows.size,
        "maximum_disagreement_m3s": max(discrepancies),
        "times_checked_per_issue": 289,
    }
    return all_rows, info


def summary(signed, target, times, allowed):
    select = allowed & np.isfinite(target).all(axis=1)
    n = int(select.sum())
    if n == 0:
        return {"n": 0}
    y = target[select, 2:]
    e = signed[select]
    assert e.shape == (n, 3, 12)
    d = times[select]
    independent = u.independent(d)
    return {
        "n": n,
        "disjoint_n": len(independent),
        "all": u.compare(e, y),
        "leads": {str(i + 3): u.compare(e[:, :, i], y[:, i]) for i in range(12)},
        "disjoint": u.compare(e[independent], y[independent]),
        "mean": u.compare(e.mean(axis=2), y.mean(axis=1)),
        "blocks": u.uncertainty(e, d),
    }


def qualify(s):
    def scale(m, field="rms"):
        return m["ensemble"][field] / min(m["hold"][field], m["latest"][field])

    default = s["Dayflow"][2]
    cases = {
        "overall": scale(default["all"]["all"]) < 1
        and scale(default["all"]["all"], "mae") < 1,
        "disjoint": scale(default["all"]["disjoint"]) < 1,
        "annual": all(scale(default[str(year)]["all"]) <= 1.02 for year in u.YEARS),
        "latency": all(
            scale(s["Dayflow"][delay]["all"]["all"]) <= 1.02 for delay in u.DELAYS
        ),
        "proxy": scale(s["four_provisional"][2]["all"]["all"]) <= 1.05,
    }
    return {
        "passed": bool(all(cases.values())),
        "grades": {k: bool(v) for k, v in cases.items()},
    }


def main():
    lock = Path("fallback.sha256")
    assert not Path("week.json").exists()
    for line in lock.read_text().splitlines():
        sha, f = line.split("  ", 1)
        assert Path(f).name == f and a.sha(Path(f)) == sha
    assert a.sha(Path(bay.__file__)) == Path("runner-digest.txt").read_text().strip()
    dates, days, x, primary, launch = u.assemble()
    previous, histories, _ = u.simulate(days, x, launch)
    pred = np.stack(
        [
            r.estimate(x, days, launch, delay, previous[i])[0]
            for i, delay in enumerate(u.DELAYS)
        ]
    )
    rows = launch[:, None] + np.arange(14)[None, :]
    ref = {
        "Dayflow": primary[rows],
        "DTO": x[rows],
        "four_provisional": u.support(dates)[rows],
    }
    original = Path("drainage-errors.npz")
    assert a.sha(original) == dto.read(Path("drainage.json"))["error_sha256"]
    with np.load(original, allow_pickle=False) as data:
        assert np.array_equal(data["launch_ordinal"], days[launch])
        assert np.array_equal(data["limits_ordinal"], histories)
        for tag, y in ref.items():
            assert np.array_equal(pred - y[None, :, None, :], data[tag], equal_nan=True)
    weekly, check = fallback(dates, days, x, launch, histories)
    methods = np.stack(
        [
            np.broadcast_to(weekly[:, :, None], pred[:, :, 0].shape),
            pred[:, :, 0],
            pred[:, :, -1],
        ],
        axis=2,
    )
    years = np.array([dates[i].year for i in launch])
    panels = {"all": years > 0, **{str(yr): years == yr for yr in u.YEARS}}
    arrays = {"launch_ordinal": days[launch]}
    scores = {}
    with patch.object(u, "METHODS", TAGS):
        for key, y in ref.items():
            e = methods[:, :, :, 2:] - y[None, :, None, 2:]
            e[:, ~np.isfinite(y).all(axis=1)] = np.nan
            arrays[key] = e
            scores[key] = {
                h: {
                    p: summary(e[i], y, days[launch], mask)
                    for p, mask in panels.items()
                }
                for i, h in enumerate(u.DELAYS)
            }
            print(
                key,
                {
                    k: round(float(v["rms"]), 2)
                    for k, v in scores[key][2]["all"]["all"].items()
                },
            )
    decision = qualify(scores)
    print("weekly fallback", check, decision)
    dest = Path("week-errors.npz")
    np.savez_compressed(dest, **arrays)
    a.store(
        "week",
        {
            "identity": a.sha(lock),
            "error_sha256": a.sha(dest),
            "runner": check,
            "description": "hold is the weekly fallback, latest holds one DTO, ensemble is unchanged",
            "delays": u.DELAYS,
            "methods": TAGS,
            "scores": scores,
            "decision": decision,
        },
    )


if __name__ == "__main__":
    main()
