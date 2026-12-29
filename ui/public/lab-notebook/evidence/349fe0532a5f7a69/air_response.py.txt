"""A change of air temperature as forcing, including matched UTC phases."""

import json

import numpy as np
from climate_score import HERE, load_year, put, sun
from climate_memory import make
from heat_climate import background, DAY
from noaa_air import EVENT, LEADS, STARTS, archive

PERIODS = {
    "first": (0, 2),
    "early": (2, 5),
    "whole": (0, 14),
    "week2": (7, 14),
    "day14": (13, 14),
}
MODES = ("solar", "seasonal", "five", "continuous")


def air(t, records):
    a = records[archive.date(t)]
    assert a["start"] == t and a["source_issue"] == t - 20 * 3600
    if not a["complete"]:
        return None
    phases = np.array([a["checks"][str(l)]["air"] for l in LEADS]).reshape(15, 3)
    assert np.isfinite(phases).all()
    return phases.mean(axis=1)


def shock(mode, met, normal, carry):
    perturbation = (met - met[0]) - (normal - normal[0])
    if mode == "five":
        perturbation[6:] = 0.0
    else:
        assert mode == "continuous"
    correction = np.zeros(15)
    for d in range(1, 15):
        correction[d] = carry * correction[d - 1] + (1.0 - carry) * perturbation[d]
    return np.interp(np.arange(1, 337), np.arange(15) * 24, correction)


def predict(t, h, base, coeff, met, supplement=None):
    model = make()(h, t, coeff, base)[:, 1]
    clean = base[:, 5]
    keep = (
        "wave" not in coeff
        or not np.array_equal(clean, base[:, 4])
        or np.sum(h[:, 0] > t - DAY) < 18
    )
    result = {"solar": clean, "seasonal": model}
    if not keep:
        stamps = t + (np.array(LEADS) - 20) * 3600
        normal = (background(stamps) @ np.asarray(coeff["wave"])).reshape(15, 3).mean(1)
        memory = coeff["memory"]["1"][0]
        assert 0 <= memory <= 1
    for mode in MODES[2:]:
        change = 0.0 if keep else shock(mode, met, normal, memory)
        result[mode] = model + change
    return np.stack([result[k] for k in MODES], axis=-1).reshape(14, 24, -1)


def metrics(rows):
    z = np.vstack(rows)
    x = np.isfinite(z[:, 0])
    assert np.array_equal(np.isfinite(z), np.broadcast_to(x[:, None], z.shape))
    z = z[x]
    if not len(z):
        return None
    return {
        k: dict(
            n=len(a),
            rmse=np.sqrt(np.mean(a * a)),
            mae=np.mean(abs(a)),
            bias=np.mean(a),
            p90=np.quantile(abs(a), 0.9),
        )
        for k, a in zip(MODES, z.T, strict=True)
    }


def grade(year, records, group_name, *, event=False):
    names, groups, data, base, obs = load_year(year)
    coeff = json.loads((HERE / "climate-coefficients.json").read_text())
    scope = [
        (i, int(t))
        for i, t in enumerate(sun.ISSUES)
        if t in ([EVENT] if event else STARTS)
    ]
    rows = {site: [] for site in groups[group_name]}
    provided = []
    for i, t in scope:
        met = air(t, records)
        if met is None:
            continue
        records_at_issue = {}
        for site in rows:
            j = names.index(site)
            current = base[i, j].reshape(336, 6)
            if not np.isfinite(current[0, 0]):
                continue
            history = data[site]
            prior = history[history[:, 0] <= t]
            trial = predict(t, prior, current, coeff[site], met, site)
            assert np.isfinite(trial).all()
            y = obs[i, j]
            coverage = np.isfinite(y)
            valid = coverage.sum(1) >= 18
            z = np.where(coverage[..., None], trial - y[..., None], 0.0)
            e = z.sum(1) / np.maximum(1, coverage.sum(1)[:, None])
            e[~valid] = np.nan
            rows[site].append(e)
            records_at_issue[site] = dict(
                valid=int(valid.sum()),
                errors=[
                    [float(u) for u in a] if ok else None
                    for a, ok in zip(e, valid, strict=True)
                ],
            )
        provided.append(dict(t=t, series=records_at_issue))
    out = dict(scheduled=len(scope), complete=len(provided), issuances=provided)
    if len(provided) < (1 if event else 8):
        return out
    stats = {}
    for key, (lo, hi) in PERIODS.items():
        allrows = [a[lo:hi] for v in rows.values() for a in v]
        stats[key] = metrics(allrows)
    sites = {s: metrics(v) if v else None for s, v in rows.items()}
    out.update(sites=sites, stats=stats)
    results = out["checks"] = {}
    for m in MODES[2:]:
        gains = all(
            stats[k][m][mtr] < stats[k]["seasonal"][mtr]
            for k in ("whole", "week2")
            for mtr in ("rmse", "mae")
        )
        day = stats["day14"][m]["rmse"] <= stats["day14"]["seasonal"]["rmse"]
        tail = stats["whole"][m]["p90"] <= stats["whole"]["seasonal"]["p90"]
        worst = max(
            (r[m]["rmse"] / r["seasonal"]["rmse"] - 1, s) for s, r in sites.items() if r
        )
        results[m] = dict(
            gains=gains,
            day=day,
            tail=tail,
            worst=worst,
            safe=bool(gains and day and tail and worst[0] <= 0.05),
        )
    return out


def run(name="air-response"):
    records = json.loads((HERE / "air-vintages.json").read_text())
    summary = {}
    for label in ("rivers", "interior"):
        for y in (2023, 2024, 2026, "event"):
            report = grade(
                y if y != "event" else 2024, records, label, event=y == "event"
            )
            summary[f"{y}-{label}"] = report
            print(
                y,
                label,
                report["complete"],
                [
                    round(m["rmse"], 4)
                    for m in report.get("stats", {}).get("whole", {}).values()
                ],
                [m["safe"] for m in report.get("checks", {}).values()],
            )
    put(name + ".json", summary)


if __name__ == "__main__":
    run()
