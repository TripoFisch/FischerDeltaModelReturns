"""After-freeze independent arithmetic and prospective input isolation checks."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np

import trial
from alternatives import candidates
from fetch_gates import A8, SL, lock, put, sha
from retry import canonical
from trial import BASE, DAY, EC, OUT, TEMPERATURE, N

METHODS = (
    "last",
    "day",
    "mean",
    "tide",
    "sun_relax",
    BASE,
    "h24_0.25",
    "fortnight24",
    "phase_0.05",
    "range_0.5",
)
GROUPS = {
    "all": (0, 14),
    "early": (0, 3),
    "middle": (3, 7),
    "late": (7, 14),
    "before": (0, 10),
    "after": (10, 14),
}


def read(name):
    z = json.loads(Path(name + ".json").read_bytes())
    assert z["identity"] == lock(name + ".sha256")
    return z


def traces(name, source):
    path = OUT / (name + ".npz")
    assert source["private"][path.name] == sha(path.read_bytes())
    with np.load(path, allow_pickle=False) as f:
        return {k: f[k] for k in f.files}


def hidden(sample, launch):
    a = sample.copy()
    a[launch * N :, 2] = -999.0
    return trial.window(a, launch, "primary")


def cases(year, weather, report, extra):
    with patch.object(trial, "unpack", canonical):
        data = trial.load_year(year)
    checked = {}
    arrays = {}
    for name, s in report["fields"].items():
        sitevar, issue = name.split("_")
        site, var = sitevar.split("-")
        pos = {15: 1, 29: 2}[int(issue[6:8])]
        if "metrics" not in s["primary"]:
            continue
        primary = traces(name, report)
        y = primary["primary_obs"]
        observed = trial.window(data[sitevar], pos, "primary")
        assert np.allclose(y, observed.obs, equal_nan=True)
        assert np.count_nonzero(np.isfinite(y)) == s["primary"]["support"]["test_n"]
        x = hidden(data[sitevar], pos)
        assert np.array_equal(x.train, observed.train, equal_nan=True)
        h = hidden(data[site + "-" + TEMPERATURE], pos).train if var == EC else None
        forecast = weather["cases"][issue]
        p, _, _ = trial.estimate(
            x.train, x.history, x.query, h, forecast, site, "primary"
        )
        hist = {k: primary["primary_" + k] for k in p}
        if var == TEMPERATURE:
            other = traces("alternate_" + name, extra)
            alt, _ = candidates(
                x.train, x.history, x.query, trial.air(forecast, site, "primary")
            )
            p.update(alt)
            for k in alt:
                if k in hist:
                    assert np.array_equal(other["primary_" + k], hist[k])
                hist[k] = other["primary_" + k]
            traces_by_case = {}
            for stress in ("primary", "six_hours", "nearest", "cleaned", "stale"):
                byname = {"obs": primary[stress + "_obs"]}
                for m in METHODS:
                    key = stress + "_" + m
                    byname[m] = (primary if key in primary else other)[key]
                traces_by_case[stress] = byname
            arrays[name] = traces_by_case
        change = max(np.max(abs(v - hist[k])) for k, v in p.items())
        flagged = np.isfinite(y) & ~np.isfinite(primary["cleaned_obs"])
        assert change < 1.0e-9
        checked[name] = {
            "n": int(np.isfinite(y).sum()),
            "models": len(p),
            "max_forecast_change": float(change),
            "suspect": int(flagged.sum()),
            "missing_by_day": np.isnan(y.reshape(14, -1)).sum(1).tolist(),
        }
    return checked, arrays


def score(subset, stress, period):
    a, b = GROUPS[period]
    mask = slice(a * DAY, b * DAY)
    grp = [row[stress] for row in subset]
    obs = [r["obs"][mask] for r in grp]
    n = sum(int(np.isfinite(y).sum()) for y in obs)
    obs_high = [y >= np.nanquantile(y, 0.9) for y in obs]
    metrics = {}
    for m in METHODS:
        differences = []
        positive = []
        exposed = []
        for y, q, o in zip(obs, obs_high, grp, strict=True):
            p = o[m][mask]
            valid = np.isfinite(y)
            differences.extend(p[valid] - y[valid])
            positive.extend(p[q] - y[q])

            def dh(z):
                return np.maximum(z - 24, 0.0).sum() / 4.0

            exposed.append(abs(dh(p[valid]) - dh(y[valid])))
        assert len(differences) == n
        rmse = lambda a: trial.r(np.sqrt(np.mean(np.square(a))))
        metrics[m] = {
            "rmse": rmse(differences),
            "hot": rmse(positive),
            "n_high": len(positive),
            "abs_deg_h": trial.r(sum(exposed)),
            "bias": trial.r(np.mean(differences)),
        }
    return {"n": n, "methods": metrics}


def audit():
    key = lock("audit.sha256")
    weather = read("forcing")
    out = {"identity": key, "cases": {}, "comparison": {}}
    for primary, alt in (("development", "alternate"), ("transfer", "reserved")):
        report = read(primary)
        extra = read(alt)
        checks, arrays = cases(report["year"], weather, report, extra)
        out["cases"].update(checks)
        groups = {"all": [*arrays.values()]}
        for tag in (SL, A8, "071500", "072900"):
            group = [
                row
                for k, row in arrays.items()
                if k.startswith(tag + "-") or k.endswith(tag)
            ]
            if group:
                groups[tag] = group
        result = out["comparison"][primary] = {
            "primary": {p: score(groups["all"], "primary", p) for p in GROUPS}
        }
        result["subsets"] = {
            k: score(v, "primary", "all") for k, v in groups.items() if k != "all"
        }
        result["stress"] = {
            k: score(groups["all"], k, "all")
            for k in ("stale", "nearest", "six_hours", "cleaned")
        }
        for m, row in result["primary"]["all"]["methods"].items():
            a = report if m in report["temperature_models"] else extra
            target = (
                a["choices"]["pooled"]
                if primary == "development"
                else a["comparison"]["primary"]["pooled"]
            )
            assert abs(row["rmse"] - target[m]) < 2.0e-6
        print(
            primary,
            {
                p: [v["n"], *[v["methods"][m]["rmse"] for m in (BASE, "fortnight24")]]
                for p, v in result["primary"].items()
            },
        )
    put(Path("audit.json"), out)


if __name__ == "__main__":
    audit()
