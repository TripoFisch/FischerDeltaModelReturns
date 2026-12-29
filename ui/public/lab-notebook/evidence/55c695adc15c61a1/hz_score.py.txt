"""Same daily forecasts and thermal exposure checks on common target dates."""

import numpy as np
from prepare_spawn import SITES
from ri_alert import alerts
from ri_model import scores, stress

from hz_model import scenarios
from hz_source import sample, save, source

F = slice(5, 8)
INDEPENDENT = (0, 14, 22)
YEARS = (2023, 2024, 2026)
CONTROLS = ("base", "last", "mean", "previous_hold", "previous_adjusted")


def ratios(data):
    report = {}
    fields = ("all", "last")
    for name, value in data.items():
        if name in ("last", "mean"):
            continue
        report[name] = 0.25 * sum(
            value[k][zone] / data["base"][k][zone]
            for k in fields
            for zone in ("FTA", "Feather")
        )
    return report


def aggregate(f, truth, pred):
    whole = truth["temp"][:, F]
    models = {"base": f["branch"], "last": f["hold"], "mean": f["mean"]} | pred
    times = f["issue"][:, None] + 86400 * np.arange(1, 15)
    outcome = scores(whole, models, times)
    keys = ("all", "last", "first", "seventh", "week2")

    def row(a):
        return {
            k: {
                "Feather": a[k]["error"],
                "FTA": a[k]["stations"][0],
                "FOW": a[k]["stations"][1],
                "GRL": a[k]["stations"][2],
            }
            for k in keys
        }

    return outcome["coverage"], {k: row(v) for k, v in outcome["scores"].items()}


def certification(data, full, a):
    result = {}
    for name, row in data.items():
        if name in ("base", "last", "mean"):
            continue
        x, y = full[name], full["base"]
        tests = {
            f"{q}_{r}": bool(row[q][r] < data["base"][q][r])
            for q in ("all", "last")
            for r in ("Feather", "FTA")
        }
        for q in ("all", "last"):
            tests[q + "_combined"] = bool(x[q]["error"] <= y[q]["error"] + 1e-10)
            tests[q + "_station"] = bool(
                (np.asarray(x[q]["stations"]) - np.asarray(y[q]["stations"])).max()
                <= 0.05
            )
        result[name] = {
            "temperature": tests,
            "daily": all(tests.values()),
            "exposure": {k: v[name]["pass"] for k, v in a.items()},
        }
    return result


def evaluate(y):
    f, truth = source(y)
    forecasts, diag = scenarios(f)
    inputs, observations = sample(y)
    index, history, baseline, last = inputs
    dates = index[:, None] + np.arange(1, 15)
    z, clean = observations[:2]
    allsites = {
        "base": baseline,
        "last": np.broadcast_to(last[..., None], baseline.shape),
        "mean": np.broadcast_to(history[:, :, -1:], baseline.shape),
    }
    for name, x in forecasts.items():
        v = baseline.copy()
        v[:, F] = x
        allsites[name] = v
    support, data = aggregate(f, truth, forecasts)
    full = scores(z, allsites, dates)
    whole = {
        key: {m: row[m]["error"] for m in ("all", "last")} | {"affected": row["change"]}
        for key, row in full["scores"].items()
    }
    info = {
        "sites": SITES,
        "branch": support,
        "all": full["coverage"],
        "starts": f["issue"],
        "checks": diag,
    }
    save(f"starts-{y}", info)
    a = alerts(y, inputs, observations, allsites)
    compact = {
        case: {
            k: {
                m: v[m]
                for m in (
                    "n",
                    "dates",
                    "miss",
                    "false",
                    "unknown",
                    "possible_miss",
                    "possible_false",
                    "warm",
                    "cool",
                    "warm_dates",
                    "day14",
                )
            }
            | {"delta": v["against"]["median"], "pass": v["pass"]}
            for k, v in obj.items()
        }
        for case, obj in a.items()
    }
    save(f"alerts-{y}", compact)
    gates = certification(data, full["scores"], a)
    save(f"scores-{y}", {"branches": data, "pooled": whole, "gate": gates})
    return ratios(data), f, truth, allsites, dates, clean


def perturb(y, source_data, selected):
    _, f, t, all_sites, dates, clean = source_data
    candidates = tuple(dict.fromkeys((*CONTROLS, selected)))
    main = {k: all_sites[k] for k in candidates}
    summary = stress(t["temp"], main, dates, clean)
    disjoint = list(INDEPENDENT)
    run = scores(
        t["temp"][disjoint], {k: v[disjoint] for k, v in main.items()}, dates[disjoint]
    )
    tests = {"main": (f, t, {})}
    for case in ("civil", "embargo", "cold", "warm"):
        tests[case] = (*source(y, case), {})
    for case, kwargs in (
        ("strict", {"strict": True}),
        ("WQ4", {"site": "WQ425"}),
        ("WQ5", {"site": "WQ525"}),
        ("refined", {"substeps": 32}),
    ):
        tests[case] = (f, t, kwargs)
    quality = {}
    for key, (p, observed, kwargs) in tests.items():
        pred, meta = scenarios(p, **kwargs)
        current = {k: pred[k] for k in candidates if k in pred}
        coverage, daily = aggregate(p, observed, current)
        removed = []
        ok = np.isfinite(observed["temp"][:, F]) & np.isfinite(p["branch"])
        for block in summary["blocks"]:
            full = ok.copy()
            full[block] = False

            def rmse(x, m=full, v=observed):
                error = np.where(m, (x - v["temp"][:, F]) ** 2, np.nan)
                return np.sqrt(np.nanmean(error, axis=(0, 2)))

            a, b = rmse(pred[selected]), rmse(p["branch"])
            removed.append(
                {
                    "FTA": a[0] - b[0],
                    "Feather": np.sqrt(np.mean(a * a)) - np.sqrt(np.mean(b * b)),
                }
            )
        quality[key] = {
            "selected": selected,
            "admissible": meta["admissible"],
            "coverage": coverage,
            "scores": daily,
            "delete_launch_week": removed,
        }
    save(f"stress-{y}", {"separate": run, "main": summary, "tests": quality})
