"""Paired checks on clocks, missingness, instrument scenarios and future masking."""

import sys

import numpy as np
from forcing_source import launch

from evaluate_spawn import ALL, extra_codes, predict_all
from hour_spawn import compare
from predict_spawn import CONTROLS
from prepare_spawn import CASES, GROUPS, NOMINAL, sample
from score_spawn import score
from spawn_inputs import read, save


def clocks(y, variant):
    x, q = sample(y, variant)
    for s, i, n in (("spring", 0, 22), ("summer", 22, 17)):
        a, b, _ = launch(y, s, variant)
        for k in a:
            np.testing.assert_allclose(
                a[k][:n], x[k][i : i + n], rtol=2e-15, atol=1e-10
            )
        np.testing.assert_allclose(
            b[:n, :8], q["temp"][i : i + n, :8], rtol=0, atol=1e-10
        )
        np.testing.assert_allclose(b[:n, 8:], q["flow"][i : i + n], rtol=0, atol=1e-10)


def masked(y, variant, choice, predictions, local):
    # Remove the measured future before constructing all input arrays. Compare
    # exact support, point estimates, and hourly paths through each issue.
    tests = []
    for stop in (1, 15, 23):
        x, q = sample(y, variant, local=local, truncate=stop)
        assert (
            not np.isfinite(q["hourly"][-1]).any()
            and not np.isfinite(q["flow"][-1]).any()
        )
        before = predict_all(x, variant, choice, local)
        n = 0
        largest = 0.0
        for a, b in zip(predictions, before, strict=True):
            assert list(a) == list(b)
            for k in a:
                lhs = a[k][:stop]
                rhs = b[k]
                np.testing.assert_allclose(lhs, rhs, rtol=0, atol=1e-9)
                ok = np.isfinite(rhs)
                n += int(ok.sum())
                if ok.any():
                    largest = max(largest, float(abs(lhs - rhs)[ok].max()))
        tests.append({"through": int(x["time"][-1]), "finite": n, "max": largest})
    return tests


def brief(score):
    out = {}
    for k, v in score.items():
        p = v["point"]
        z = v["warm"]
        out[k] = {
            "n": p["all"]["n"],
            "rmse": p["all"]["rmse"],
            "mae": p["all"]["mae"],
            "p90": p["all"]["p90"],
            "week": p["week2"]["rmse"],
            "week_mae": p["week2"]["mae"],
            "last": p["day14"]["rmse"],
            "day": z["day"],
            "three": z["three"],
            "passed": v.get("passed"),
            "failed": v.get("missed", {}),
        }
    return out


def hour_compact(modes, truth, sites):
    d = compare(modes, truth, sites)
    rows = {}
    for k, z in d.items():
        rows[k] = {n: z[n] for n in ("n", "six", "three")}
        for metric in ("error", "week2", "day14", "degree_hours", "run", "hour_count"):
            e = z[metric]
            rows[k][metric] = [e["rmse"], e["mae"]] if e else None
    return rows


def run(y, choice, local=True):
    causality = {}
    scores = {}
    detail = {}
    profiles = {}
    spatial = {}
    main_x, main_obs = sample(y, local=local)
    predictions = predict_all(main_x, "main", choice, local)
    initial = main_obs["ready"][..., None] & np.isfinite(main_obs["temp"])
    for variant in (*CASES, "quality", "sensor_high", "sensor_low"):
        if variant in ("main", "quality", "sensor_low", "sensor_high"):
            x, obs = main_x, main_obs
            t, f, h = predictions
        else:
            x, obs = sample(y, variant, local=local)
            t, f, h = predict_all(x, variant, choice, local)
        if variant in ("main", "civil", "embargo"):
            clocks(y, variant)
            causality[variant] = masked(y, variant, choice, (t, f, h), local)
        shift = {"sensor_high": 0.3, "sensor_low": -0.3}.get(variant, 0)
        support = initial.copy()
        if variant == "quality":
            support &= obs["clean"]
        target = np.where(support, obs["temp"] + shift, np.nan)
        hourly = np.where(support[..., None], obs["hourly"] + shift, np.nan)
        primary = (*CONTROLS, *extra_codes(choice))
        group = scores[variant] = {}
        events = profiles[variant] = {}
        active = {
            k: h[k]
            for k in ("raw", "daily", "flat", choice["profile"], choice["hybrid"])
        }
        for name, g in {**GROUPS, "all": ALL}.items():
            group[name] = brief(score(t, target, g, primary, CONTROLS))
            events[name] = hour_compact(active, hourly, g)
            if variant == "main":
                for season, s in (
                    ("may", slice(None, NOMINAL[0])),
                    ("july", slice(NOMINAL[0], None)),
                ):
                    temp = {k: v[s] for k, v in t.items()}
                    detail[season + "-" + name] = brief(
                        score(temp, target[s], g, primary, CONTROLS)
                    )
        if local:
            mask = x["spatial"]
            temp = {k: v[mask] for k, v in t.items()}
            methods = (
                *CONTROLS,
                "process",
                choice["weather"],
                "process_" + choice["weather"],
            )
            spatial[variant] = brief(score(temp, target[mask], ALL, methods, CONTROLS))
    save(f"stress-{y}", scores)
    save(f"calendar-{y}", detail)
    save(f"limits-{y}", profiles)
    save(f"masked-{y}", causality)
    if local:
        save(f"local-stress-{y}", spatial)
    print(y, {k: z["all"][choice["blend"]]["rmse"] for k, z in scores.items()})


if __name__ == "__main__":
    if sys.argv[1:] == ["development"]:
        run(2023, read("choice")["selected"])
    elif sys.argv[1:] == ["challenge"]:
        from freeze_spawn import verify

        verify()
        for y in (2024, 2026):
            run(y, read("choice")["selected"])
    else:
        raise ValueError("Specify development or challenge")
