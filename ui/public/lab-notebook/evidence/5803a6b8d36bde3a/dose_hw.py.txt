"""Water temperature exposure for project indicators. No fish observations."""

import numpy as np

from archive_hw import CONTROL, THRESHOLDS, WORK, read, save, scenarios

TRIALS = ("middle", "autocorrelation", "contrastmean", "transition")
CHECK = CONTROL[1:]


def daily(year, season, x, names=TRIALS):
    n = np.isfinite(x["truth"]).sum(-1)
    y = np.where(n >= 18, np.nansum(x["truth"], axis=-1) / np.maximum(n, 1), np.nan)
    p = {k: x["ref"][..., j].mean(-1) for j, k in enumerate(CONTROL)}
    for k in names:
        with np.load(WORK / f"{k}-{year}-{season}.npz") as z:
            p[k] = z["full"]
    assert all(
        np.array_equal(np.isfinite(z), np.isfinite(p["smooth"])) for z in p.values()
    )
    return y, p


def outside(z, a, b):
    return (z < a) | (z > b)


def detect(y, p, a, b):
    obs = outside(y, a, b)
    row = {
        "n": y.size,
        "cold": np.sum(y < a),
        "hot": np.sum(y > b),
        "observed": obs.sum(),
    }
    methods = row["methods"] = {}
    for k, v in p.items():
        alarm = outside(v, a, b)
        methods[k] = {
            "missed": np.sum(obs & ~alarm),
            "false": np.sum(~obs & alarm),
            "cold_missed": np.sum((y < a) & (v >= a)),
            "hot_missed": np.sum((y > b) & (v <= b)),
            "cold_false": np.sum((y >= a) & (v < a)),
            "hot_false": np.sum((y <= b) & (v > b)),
        }
    return row


def duration(y, p, a, b):
    obs = outside(y, a, b)
    count = obs.sum(1)
    row = {"n": len(y), "measured": count.mean(), "rate": (count > 0).mean()}
    methods = row["methods"] = {}
    for k, v in p.items():
        t = outside(v, a, b).sum(1)
        e = t - count
        methods[k] = {
            "days": t.mean(),
            "mae": abs(e).mean(),
            "bias": e.mean(),
            "rmse": np.mean(e**2) ** 0.5,
            "brier": np.mean((t > 0) != (count > 0)),
            "probability": (t > 0).mean(),
        }
    return row


def score(y, p, bounds):
    a, b = bounds
    ok = np.isfinite(y) & np.isfinite(p["smooth"])
    out = {}
    for name, mask in (
        ("days", ok),
        ("far", ok & (np.minimum(abs(y - a), abs(y - b)) > 0.5)),
        ("weeks", ok.all(-1)),
    ):
        report = duration if name == "weeks" else detect
        out[name] = report(y[mask], {k: v[mask] for k, v in p.items()}, a, b)
    return out


def replay(year, season, x):
    y, p = daily(year, season, x)
    prev = read("weekly-exposure.json")
    result = {}
    for kind in ("interior", "rivers"):
        for j in (1, 2):
            subset = lambda z, kind=kind, j=j: z[:, x[kind], (j - 1) * 7 : j * 7]
            row = result[f"{year}-{season}-{kind}-{j}"] = {}
            for name, bounds in THRESHOLDS.items():
                panel = row[name] = score(
                    subset(y), {k: subset(v) for k, v in p.items()}, bounds
                )
                if season == "summer":
                    w = panel["weeks"]
                    ref = prev[f"{year}-{kind}-{j}"]["allweeks"][name]
                    assert (
                        w["n"] == ref["n"]
                        and abs(w["measured"] + ref["actual"] - 7) < 1e-9
                    )
                    for k, k0 in (
                        ("short", "weather"),
                        ("seasonal", "seasonal"),
                        ("hold", "hold"),
                    ):
                        for item in ("mae", "brier"):
                            assert (
                                abs(w["methods"][k][item] - ref["results"][k0][item])
                                < 1e-9
                            )
    return result


def passes(v, key, name):
    info = v["methods"]
    checks = {}
    for k in CHECK:
        if key == "weeks":
            checks[k] = info[name]["brier"] <= info[k]["brier"] and all(
                info[name][j] < info[k][j] for j in ("mae", "rmse")
            )
        else:
            checks[k] = all(info[name][j] <= info[k][j] for j in ("missed", "false"))
    return checks


def summary(out):
    sums = {}
    for season in ("spring", "summer"):
        for species in THRESHOLDS:
            panels = [item[species] for k, item in out.items() if season in k]
            for key in ("days", "far", "weeks"):
                z = [v[key] for v in panels]
                n = sum(r["n"] for r in z)
                l = sums[f"{season}-{species}-{key}"] = {"n": n, "panels": len(panels)}
                if key == "weeks":
                    if season == "summer":
                        assert n == 9111
                    l["observed_days"] = sum(r["measured"] * r["n"] for r in z) / n
                else:
                    l.update(
                        observed=sum(r["observed"] for r in z),
                        empty=sum(r["observed"] == 0 for r in z),
                    )
                for m in (*CONTROL, *TRIALS):
                    a = l[m] = {}
                    for k in z[0]["methods"][m]:
                        power = 2 if k == "rmse" else 1
                        if key == "weeks":
                            a[k] = (
                                sum(r["methods"][m][k] ** power * r["n"] for r in z) / n
                            ) ** (1 / power)
                        else:
                            a[k] = sum(r["methods"][m][k] for r in z)
                    for check in CHECK:
                        a[check] = sum(passes(v, key, m)[check] for v in z)
                    a["passes"] = sum(all(passes(v, key, m).values()) for v in z)
    return sums


if __name__ == "__main__":
    out = {}
    for y, s, x in scenarios():
        out.update(replay(y, s, x))
    save("dose-full.json", out)
    sums = summary(out)
    save("dose.json", sums)
    for k, v in sums.items():
        if "far" not in k:
            print(
                k,
                v["n"],
                [
                    (
                        m,
                        round(float(v[m].get("mae", v[m].get("missed"))), 4),
                        round(float(v[m].get("brier", v[m].get("false"))), 4),
                        int(v[m]["passes"]),
                    )
                    for m in ("smooth", *TRIALS)
                ],
            )
