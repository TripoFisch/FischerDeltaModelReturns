"""Common higher-is-worse metrics and unchanged replacement checks."""

import numpy as np

from archive_hw import CONTROL, EPISODES, WORK, paired, save, scenarios, scores

BASE = CONTROL[1:]


def metrics(x, codes):
    assert x.ndim == 3 and x.shape[1:] == (len(codes), 14)
    return {
        "whole": scores(x),
        "week2": scores(x[:, :, 7:]),
        "day14": scores(x[:, :, 13:]),
        "sites": {s: scores(x[:, j]) for j, s in enumerate(codes)},
    }


def compare(r, q):
    lost = [
        f"{window}-{key}"
        for window in ("whole", "week2")
        for key in ("rmse", "mae")
        if q[window][key] >= r[window][key]
    ]
    if q["day14"]["rmse"] > r["day14"]["rmse"]:
        lost.append("day14")
    if q["whole"]["p90"] > r["whole"]["p90"]:
        lost.append("tail")
    worst = max(
        (q["sites"][s]["rmse"] / v["rmse"] - 1, s) for s, v in r["sites"].items() if v
    )
    if worst[0] > 0.05:
        lost.append("station")
    return {"lost": lost, "worst": worst, "safe": not lost}


def grade(year, season, data, method, forecast, original=None):
    ref = data["ref"][..., 3]
    assert ref.shape == forecast.shape
    assert np.array_equal(np.isfinite(ref), np.isfinite(forecast))
    np.testing.assert_array_equal(ref[~data["active"]], forecast[~data["active"]])
    v = paired(forecast, data["truth"])
    err = data["error"]
    np.testing.assert_array_equal(np.isfinite(v), np.isfinite(err[..., 3]))
    full = forecast.mean(-1)
    result = {}
    samples = {"all": np.ones(len(v), bool)}
    if season == "summer":
        samples["new"] = data["new"]
        if year in EPISODES:
            i = EPISODES[year]
            samples["event"] = np.arange(len(v)) // 14 == i // 14
    for group in ("interior", "rivers"):
        ix = data[group]
        names = data["names"][ix]
        for label, mask in samples.items():
            panel = result[f"{year}-{season}-{group}-{label}"] = {}
            for j, name in enumerate(CONTROL):
                panel[name] = metrics(err[mask][:, ix][..., j], names)
            if original is not None:
                panel["previous"] = metrics(original[mask][:, ix], names)
            q = panel[method] = metrics(v[mask][:, ix], names)
            panel["checks"] = {
                m: compare(panel[m], q)
                for m in (*BASE, *(("previous",) if original is not None else ()))
            }
    return result, v, full


def summarize(name, p):
    table = {}
    for title, cases in {
        "spring": [s for s in p if s.endswith("-all") and "-spring-" in s],
        "summer": [s for s in p if s.endswith("-all") and "-summer-" in s],
        "new": [s for s in p if s.endswith("-new")],
        "episodes": [s for s in p if s.endswith("-event") and "-interior-" in s],
    }.items():
        rows = [p[t] for t in cases]
        controls = tuple(rows[0]["checks"])
        r = table[title] = {
            "panel_count": len(rows),
            "passes": {m: sum(g["checks"][m]["safe"] for g in rows) for m in controls},
            "all_safe": sum(all(v["safe"] for v in g["checks"].values()) for g in rows),
        }
        for lag in ("whole", "week2", "day14"):
            n = sum(g[name][lag]["n"] for g in rows)
            r[lag] = {
                "n": n,
                **{
                    m: np.sqrt(
                        sum(g[m][lag]["n"] * g[m][lag]["rmse"] ** 2 for g in rows) / n
                    )
                    for m in (*controls, "hold", name)
                },
            }
        r["worst"] = max(g["checks"][m]["worst"] for m in controls for g in rows)
        r["pct"] = 100 * (r["whole"][name] / r["whole"]["smooth"] - 1)
        r["pass_mean"] = sum(
            g[name]["whole"]["rmse"] < g["smooth"]["whole"]["rmse"] for g in rows
        )
    return table


def output(family, produce):
    results = {}
    for year, season, x in scenarios():
        for key, p in produce(year, season, x):
            details, v, full = grade(year, season, x, key, p)
            np.savez_compressed(
                WORK / f"{key}-{year}-{season}.npz", residual=v, full=full
            )
            results.setdefault(key, {}).update(details)
    summary = {}
    for name, p in results.items():
        compact(name + "-scores.json", p)
        z = summary[name] = summarize(name, p)
        print(
            name,
            [
                (k, round(q["pct"], 2), q["pass_mean"], q["all_safe"])
                for k, q in z.items()
            ],
        )
    save(family + ".json", summary)


def compact(name, rows, shared="controls-scores.json"):
    """Avoid duplicating four unchanged control tables in every result file."""
    from archive_hw import HERE, get

    control = {k: {m: v[m] for m in CONTROL} for k, v in rows.items()}
    result = {
        k: {m: r for m, r in v.items() if m not in CONTROL} for k, v in rows.items()
    }
    if (HERE / shared).exists():
        assert get(shared) == control
    else:
        save(shared, control)
    assert {k: control[k] | v for k, v in result.items()} == rows
    save(name, result)


def expanded(name, shared="controls-scores.json"):
    from archive_hw import get

    controls = get(shared)
    return {k: controls[k] | v for k, v in get(name).items()}
