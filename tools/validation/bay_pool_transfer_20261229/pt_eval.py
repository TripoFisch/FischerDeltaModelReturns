"""Reverse-time transfer of the frozen WQ4 methods without reselection."""

import sys

import numpy as np
from pw_eval import calendar_subset
from pw_guard import forecasts as oxygen_forecast
from pw_guard import severity
from pw_models import CONTROLS
from pw_score import assess, comparison, day, events, safeguards, summary, timing
from pw_shift import pathways

from pt_history import CHOICE, TRIALS, history, uncertainty
from pt_lock import verify
from pt_source import YEARS, H, acquire, frame, save, timeline

MODES = ("base", "civil", "embargo", "strict", "noon")


def oxygen(x, y, ts, age):
    if len(x) == 0:
        return {"available": False}
    f = oxygen_forecast(x, age)
    return {
        k: {
            "score": timing(v - y[:, 0, 1])["short"],
            "negatives": (v < 0).sum(),
            "low6": severity(v, y[:, 0, 1], ts, 6.0),
            "day14": summary(day(v - y[:, 0, 1])[:, -1]),
        }
        for k, v in f.items()
    }


def biological(f, y, ts, mode):
    primary = events(f, y, ts, CHOICE)
    outcome = {"chosen": primary["chosen"], "safeguard": safeguards(primary)}
    for k in (*CONTROLS, "shear_anchor"):
        outcome[k] = primary[k]
    if mode == "base":
        for key in TRIALS:
            proposal = {q: key for q in CHOICE}
            doc = events(f, y, ts, proposal)
            outcome[key] = doc["chosen"]
    return outcome


def summaries(x, y, raw, ts, starts, t, data, info):
    n = len(x)
    age = info["age"]
    mode = info["mode"]
    selected, _ = pathways(x, age)
    core = {}
    for key, extra in (
        ("T", ("shear_direct", "river_anchor", "river_capacity_50_anchor")),
        ("O", ("river_anchor", "river_slow_anchor", "residual_river_pulse")),
    ):
        core[key] = {
            k: selected[key][k]
            for k in (*CONTROLS, "shear_anchor", CHOICE[key], *extra)
        }
        if mode == "base":
            for j, site in enumerate(("WQ4", "WQ5")):
                for delta in (-0.3, 0.3):
                    shifted = x.copy()
                    shifted[:, j, 0 if key == "T" else 1, -24:] += delta
                    core[key][site + "_" + str(delta)] = pathways(shifted, age)[0][key][
                        CHOICE[key]
                    ]
    trials, used = history(x, y, ts, starts, t, data, age)
    for q, row in trials.items():
        core[q].update(row)
    scores = comparison(core, y)
    if mode != "base":
        scores = {
            q: {
                k: {p: d[p] for p in ("first", "second", "short", "daily", "day14")}
                for k, d in r.items()
            }
            for q, r in scores.items()
        }
    # The earliest fully observed prior horizon is eligible only if
    # even its last hour was already available at this issue.
    allowed = {
        k: np.array(
            [
                bool(v["used"]) if k == "local_analog" else v["recent_trend"]
                for v in used
            ]
        )
        for k in TRIALS
    }
    limits = calendar_subset(ts)
    core_names = {q: (*CONTROLS, CHOICE[q]) for q in CHOICE}
    extra = {}
    for group, keep in [("separate", limits), *allowed.items()]:
        small = {}
        for site, q in enumerate(CHOICE):
            names = core_names[q] + ((group,) if group in TRIALS else ())
            reports = {}
            for name in names:
                err = core[q][name][keep] - y[keep, 0, site]
                metrics = timing(err)
                reports[name] = {k: metrics[k] for k in ("short", "daily", "day14")}
            small[q] = reports
        extra[group] = small
    if mode == "base":
        # Removing later data must leave earlier analog/drift forecasts unchanged.
        for i in (0, n // 2, n - 1):
            cutoff = t[starts[i]]
            known = np.where(ts[:, None, None] <= cutoff, y, np.nan)
            available = np.where(t[None, None] <= cutoff, data, np.nan)
            check, _ = history(
                x[: i + 1],
                known[: i + 1],
                ts[: i + 1],
                starts[: i + 1],
                t,
                available,
                age,
            )
            for q, r in check.items():
                for key, a in r.items():
                    np.testing.assert_array_equal(a[i], core[q][key][i])
    observed_oxygen = oxygen(x[:, :, 1], raw, ts, age)
    pred = {
        "criteria": assess(scores, CHOICE),
        "scores": scores,
        "extra": extra,
        "independent": limits.tolist(),
        "eligible": {k: a.sum() for k, a in allowed.items()},
        "raw_targets": observed_oxygen,
        "ranges": {
            q: {k: [v.min(), v.max()] for k, v in table.items()}
            for q, table in core.items()
        },
    }
    if mode == "base":
        pred["known_trajectories"] = used
    alerts = biological(core, y, ts, mode)
    intervals = (
        uncertainty(core, y, ts, starts, t, limits)
        if mode in ("base", "civil", "embargo")
        else {}
    )
    return pred, alerts, intervals


def run(year):
    verify()
    cache = {clock: timeline(year, clock) for clock in (True, False)}
    support = {"primary": cache[False][-1], "alternate": cache[True][-1], "windows": {}}
    all_runs = {}
    alerts = {}
    intervals = {}
    for mode in MODES:
        *args, doc, solo = frame(year, mode, cache)
        support["windows"][mode] = doc
        raw = oxygen(*solo, doc["age"])
        if doc["paired"]:
            score, flags, bands = summaries(*args, doc)
            all_runs[mode] = score | {"oxygen_only": raw}
            alerts[mode] = flags
            intervals[mode] = bands
        else:
            all_runs[mode] = {"paired": False, "oxygen_only": raw}
    for key, value in (
        ("support", support),
        ("replay", all_runs),
        ("alerts", alerts),
        ("range", intervals),
    ):
        save(f"{key}-{year}", value)
    print(year, [(k, v["paired"], v["oxygen"]) for k, v in support["windows"].items()])


def tests():
    rng = np.random.default_rng(37)
    count = 64
    starts = 175 + 24 * np.arange(count)
    length = starts[-1] + 337
    t = np.arange(length) * H
    raw = np.zeros((2, 2, length))
    raw[:, 0] = 14.0
    raw[:, 1] = 9.0

    def build(series):
        x = series[:, :, starts[:, None] + np.arange(-47, 1)].transpose(2, 0, 1, 3)
        fidx = starts[:, None] + np.arange(1, 337)
        y = series[:, :, fidx].transpose(2, 0, 1, 3)
        ts = t[fidx]
        meta = {"age": 0, "mode": "base"}
        return summaries(x, y, y, ts, starts, t, series, meta)

    original, _, bounds = build(raw)
    err = max(
        d["short"]["rmse"]
        for a in original["scores"].values()
        for k, d in a.items()
        if not k.startswith("WQ")
    )
    assert err < 1e-10 and original["eligible"]["local_analog"] == 46
    assert bounds["O"]["eligible"][-1] == 43
    noise = raw + rng.normal(0, 0.1, raw.shape)
    run, _, _ = build(noise)
    check = run["extra"]["separate"]["O"]["hold"]["day14"]["n"]
    assert check == 5
    save(
        "test",
        {
            "steady_error": err,
            "eligible": original["eligible"],
            "independent": check,
            "known_day14_errors": bounds["O"]["eligible"][-1],
        },
    )


if __name__ == "__main__":
    key = sys.argv[1]
    if key == "tests":
        tests()
    elif key == "acquire":
        acquire()
    else:
        assert int(key) in YEARS
        run(int(key))
