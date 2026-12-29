"""Evaluate a distinct set of earlier starts with no overlap in targets."""

import numpy as np
from climate_score import load_year
from air_exchange import read, put
from weather_reproduce import lib
from spring_clock import STARTS, lock
from noaa_air import LEADS, archive
from thermal_years import H, DAY, sun, predictions


def inputs():
    result = {}
    for site, coeff in read("weather-fits.json").items():
        if not coeff:
            result[site] = (None, None)
            continue
        water = lib.water.SeasonalMemory(**coeff["seasonal"])
        result[site] = (water, lib.HeatBalance(**dict(coeff, seasonal=water)))
    return result


def cycle(t, raw):
    items = raw[archive.date(t)]
    assert t == items["start"] == items["source_issue"] + 20 * H and items["complete"]
    past = items["source_issue"]
    receipts = items["checks"]
    assert all(receipts[str(k)]["status"] == "supported" for k in LEADS)
    received = max(
        receipts[str(h)][key]["modified"] for key in ("field", "index") for h in LEADS
    )
    assert received <= t
    fields = tuple((past + h * H, receipts[str(h)]["air"]) for h in LEADS)
    return lib.AirCycle(past, received, fields[:18]), lib.FortnightAir(
        past, received, fields
    )


def metrics(z):
    mask = np.isfinite(z[..., 0])
    assert np.array_equal(np.broadcast_to(mask[..., None], z.shape), np.isfinite(z))
    x = z[mask]
    if not len(x):
        return None
    names = ("hold", "seasonal", "short", "smooth")[-x.shape[1] :]
    return {
        m: dict(
            n=len(v),
            rmse=np.mean(v * v) ** 0.5,
            mae=np.mean(abs(v)),
            p90=np.quantile(abs(v), 0.9),
            bias=v.mean(),
        )
        for m, v in zip(names, x.T, strict=True)
    }


def grade(z, sites):
    scores = {
        b: metrics(z[:, :, i:]) for b, i in (("whole", 0), ("week2", 7), ("day14", 13))
    }
    loc = {s: metrics(z[:, j]) for j, s in enumerate(sites)}
    checks = {}
    for k in ("short", "seasonal"):
        if k not in scores["whole"]:
            continue
        table = {
            f"{q}-{b}": scores[b]["smooth"][q] < scores[b][k][q]
            for b in ("whole", "week2")
            for q in ("rmse", "mae")
        }
        table["day"] = scores["day14"]["smooth"]["rmse"] <= scores["day14"][k]["rmse"]
        table["tail"] = scores["whole"]["smooth"]["p90"] <= scores["whole"][k]["p90"]
        w = max(
            (a["smooth"]["rmse"] / a[k]["rmse"] - 1, s) for s, a in loc.items() if a
        )
        checks[k] = dict(
            tests=table, worst=w, safe=all(table.values()) and w[0] <= 0.05
        )
    return dict(scores=scores, sites=loc, checks=checks)


def main():
    assert read("spring-choice.json") == lock()
    raw = read("spring-inputs.json")
    models = inputs()
    names, groups, records, _, _ = load_year(2026)
    assert STARTS[-1] + 14 * DAY < sun.START
    sun.START = STARTS[0]
    sun.LAST = STARTS[-1]
    sun.DAY0 = sun.START - 910 * DAY
    sun.ISSUES = np.array(STARTS)
    solar = sun.solar()
    issued = np.full((len(STARTS), len(names)), np.nan)
    table = {k: dict(v[:, :2]) for k, v in records.items()}
    residual = np.full((*issued.shape, 14, 4), np.nan)
    for i, t in enumerate(STARTS):
        if not raw[archive.date(t)]["complete"]:
            continue
        short, long = cycle(t, raw)
        history = {s: v[v[:, 0] <= t] for s, v in records.items()}
        # Only the first six columns are used. They do not learn from earlier forecast errors.
        baselines, _ = predictions(history, t, i, groups, solar, issued, issued.copy())
        for j, s in enumerate(names):
            b = baselines[j]
            if not np.isfinite(b[0, 0]):
                continue
            kw = dict(
                solar=b[:, 5],
                cycles=b[:, 2],
                suspect=not np.array_equal(b[:, 4], b[:, 5]),
                replay=True,
            )

            def predict(met):
                return lib.predict(*models[s], met, history[s][:, :2], t, **kw)

            q = np.column_stack((b[:, 0], predict(None), predict(short), predict(long)))
            np.testing.assert_array_equal(q[:120, 2], q[:120, 3])
            obs = np.array(
                [table[s].get(u, np.nan) for u in t + sun.HOURS * H]
            ).reshape(14, 24)
            n = np.isfinite(obs).sum(1)
            v = np.nansum(q.reshape(14, 24, 4) - obs[..., None], axis=1)
            residual[i, j] = np.where(
                n[:, None] >= 18, v / np.maximum(1, n[:, None]), np.nan
            )
    r = {}
    for k, sites in groups.items():
        a = r[k] = grade(residual[:, [names.index(s) for s in sites]], sites)
        print(
            k,
            {
                name: tuple(round(w["rmse"], 4) for w in z.values())
                for name, z in a["scores"].items()
            },
        )
        print(a["checks"])
    put(
        "spring-thermal.json",
        dict(
            groups=r,
            names=names,
            starts=STARTS,
            errors=np.where(
                np.isfinite(residual), residual.astype(object), None
            ).tolist(),
        ),
    )


if __name__ == "__main__":
    main()
