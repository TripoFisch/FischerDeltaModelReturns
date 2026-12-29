"""All gauges, matching issue clocks and target days across every method."""

import numpy as np

from collect_source import read, save
from dam_source import PAST, PRESSURE, VOLUME
from dynamic_source import CONTROLS, FLOW, THERMAL, forecast
from fit_source import fit
from forcing_source import AREAS, CHALLENGE, DEV, NAMES, SEASONS, launch, shift
from transport_source import FLOW2, TEMP2, learn

THERMAL = THERMAL + TEMP2 + VOLUME + PAST + PRESSURE
FLOW = FLOW + FLOW2 + PAST + PRESSURE
from state_source import BALANCE, COMMON, FALLBACK, train

THERMAL = THERMAL + COMMON + FALLBACK
FLOW = FLOW + COMMON + BALANCE
ROUNDS = (("main", 0), ("warm", 1), ("cold", -1), ("civil", 0), ("embargo", 0))


def stats(x):
    z = x[np.isfinite(x)]
    if len(z) == 0:
        return None
    return {
        "n": len(z),
        "mae": np.mean(abs(z)),
        "rmse": np.sqrt(np.mean(z * z)),
        "p90": np.quantile(abs(z), 0.9),
        "bias": z.mean(),
    }


def assess(e, sites, full=False):
    groups = {"all": stats(e), "week2": stats(e[:, :, 7:]), "day14": stats(e[:, :, -1])}
    groups["gauges"] = {NAMES[j]: stats(e[:, k]) for k, j in enumerate(sites)}
    if full:
        groups["days"] = [stats(e[:, :, h]) for h in range(14)]
        groups["last"] = {NAMES[j]: stats(e[:, k, -1]) for k, j in enumerate(sites)}
    return groups


def safety(entry, control):
    lost = []
    if not all(control[v] for v in ("all", "week2", "day14")):
        return ["support"]
    for t in ("all", "week2"):
        for key in ("mae", "rmse"):
            if entry[t][key] >= control[t][key]:
                lost.append(t + "-" + key)
    if entry["day14"]["rmse"] > control["day14"]["rmse"]:
        lost.append("day14")
    if entry["all"]["p90"] > control["all"]["p90"]:
        lost.append("tail")
    for j, site in control["gauges"].items():
        if site is None:
            lost.append("missing-" + j)
        elif entry["gauges"][j]["rmse"] > 1.05 * site["rmse"]:
            lost.append(j)
    return lost


def score(models, y, n, full):
    panels = {}
    for group, sites in AREAS.items():
        methods = THERMAL if group.endswith("temp") else FLOW
        matched = np.isfinite(models["hold"][:, sites]) & np.isfinite(y[:, sites])
        entry = panels[group] = {
            "possible": matched.size,
            "supported": matched.sum(),
            "partial": np.sum(matched & (n[:, sites] < 24)),
            "gauges": [NAMES[j] for j in sites],
        }
        data = entry["models"] = {}
        for key in (*CONTROLS, *methods):
            e = models[key][:, sites] - y[:, sites]
            assert np.array_equal(matched, np.isfinite(e))
            assessment = data[key] = assess(e, sites, full)
            if key not in CONTROLS:
                lost = {k: safety(assessment, data[k]) for k in CONTROLS}
                assessment["lost"] = lost
                assessment["passed"] = not any(lost.values())
    return panels


def predict_year(year, fits):
    out = {}
    for season in SEASONS:
        for label, delta in ROUNDS:
            clock = label if label in ("civil", "embargo") else "main"
            f = fits["civil" if clock == "civil" else "main"]
            raw, y, n = launch(year, season, clock)
            x = shift(raw, delta)
            models = forecast(x, f, clock)
            if label == "main":
                cut = len(y) // 2
                prefix = forecast({k: v[:cut] for k, v in x.items()}, f, clock)
                for k, v in models.items():
                    np.testing.assert_allclose(v[:cut], prefix[k], rtol=0, atol=1e-9)
            r = score(models, y, n, label == "main")
            for k, v in r.items():
                out.setdefault(label, {})[season + "-" + k] = v
    return out


def summary(scores):
    result = {}
    for label, panels in scores.items():
        item = result[label] = {}
        for kind, names in (("temp", THERMAL), ("flow", FLOW)):
            compared = [v["models"] for k, v in panels.items() if k.endswith(kind)]
            z = item[kind] = {}
            for name in (*CONTROLS, *names):
                brief = z[name] = {}
                for key in ("all", "week2", "day14"):
                    vals = [m[name][key] for m in compared if m[name][key]]
                    n = sum(d["n"] for d in vals)
                    brief[key] = (
                        {
                            "n": n,
                            "rmse": (sum(d["n"] * d["rmse"] ** 2 for d in vals) / n)
                            ** 0.5,
                            "mae": sum(d["n"] * d["mae"] for d in vals) / n,
                        }
                        if n
                        else None
                    )
                if name in names:
                    brief["passed"] = sum(m[name]["passed"] for m in compared)
                    brief["gains"] = {
                        k: sum(
                            m[name]["all"]["rmse"] < m[k]["all"]["rmse"]
                            for m in compared
                            if m[k]["all"]
                        )
                        for k in CONTROLS
                    }
    return result


def run(y, fits):
    scores = predict_year(y, fits)
    concise = summary(scores)
    save(f"scores-{y}.json", scores)
    save(f"summary-{y}.json", concise)
    for species, z in concise["main"].items():
        print(y, species)
        for k, r in z.items():
            print(
                k,
                *(
                    round(float(r[window]["rmse"]), 3)
                    for window in ("all", "week2", "day14")
                ),
                r.get("passed", "-"),
                r.get("gains", {}).get("mean", "-"),
            )


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["development"]:
        models = {k: fit(k) for k in ("main", "civil")}
        for k, v in models.items():
            v["extra"] = learn(v, k)
            v["pressure"] = train(v, k)
        save("source-fits.json", models)
        run(DEV, models)
    elif sys.argv[1:] == ["challenge"]:
        from freeze_source import verify

        verify()
        for y in CHALLENGE:
            run(y, read("source-fits.json"))
    else:
        raise ValueError("Specify development or challenge.")
