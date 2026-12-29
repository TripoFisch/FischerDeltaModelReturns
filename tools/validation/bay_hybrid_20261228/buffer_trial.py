"""Distinguish a sustained weather signal from memory of one particular day."""

import numpy as np
from may_trial import (
    HERE,
    H,
    DAY,
    load_year,
    grade,
    sun,
    read,
    put,
    LIMITS,
)
from extended_heat import air_data, historical, PARAMS, change, background

KEYS = ("seasonal", "short", "smooth", "memory", "fixed", "fade", "buffer")


def trial(s, t, h, base, met, coef, r):
    first = change(t, h, base, coef, met[:6], s).reshape(336, 4)
    out = np.repeat(first[:, 3:], len(KEYS), axis=1)
    out[:, 0] = first[:, 2]
    if (
        s not in PARAMS["sites"]
        or not np.array_equal(base[:, 4], base[:, 5])
        or np.sum(h[:, 0] > t - DAY) < 18
    ):
        return out
    assert t - h[-1, 0] <= 2 * H
    coeff = PARAMS["sites"][s]
    a = coeff["memory"]
    z = met[1:] - background(t + (np.arange(14) + 0.5) * DAY) @ PARAMS["air"]
    old = z[4]
    mixed = z[2:5].mean()
    flux = np.zeros((15, 5))
    for d in range(6, 15):
        old = a * old + (1 - a) * z[d - 1]
        mixed = a * mixed + (1 - a) * z[d - 1]
        extra = np.array([z[d - 3 : d].mean(), old, z[4], z[4] * r ** (d - 5), mixed])
        flux[d] = a * flux[d - 1] + coeff["gain"] * extra
    lead = sun.HOURS / 24
    out[:, 2:] += (
        0.5
        * a ** lead[:, None]
        * np.column_stack([np.interp(lead, np.arange(15), col) for col in flux.T])
    )
    return out


def events(x):
    result = {}
    y = x[..., 0]
    for lo, hi in LIMITS:
        for edge in (0, 0.5):
            ok = np.isfinite(y)
            if edge:
                ok &= (abs(y - lo) > edge) & (abs(y - hi) > edge)
            q = (x[ok] < lo) | (x[ok] > hi)
            z = q[:, 0]
            g = result[f"{lo}-{hi}-{edge}"] = dict(n=len(z), events=z.sum())
            for j, m in enumerate(KEYS):
                p = q[:, j + 1]
                g[m] = dict(missed=(z & ~p).sum(), false=(p & ~z).sum())
    return result


def run(y):
    names, groups, records, base, obs = load_year(y)
    r = historical()
    met = air_data(y)
    coef = read("climate-coefficients.json")
    earlier = read("weather-fortnight.json")["groups"]
    assert len(met) == len(sun.ISSUES) == 142
    z = np.full((142, 12, 14, len(KEYS)), np.nan)
    daily = np.full((*z.shape[:-1], len(KEYS) + 1), np.nan)
    for i, ts in enumerate(sun.ISSUES):
        t = int(ts)
        for j, s in enumerate(names):
            b = base[i, j].reshape(336, 6)
            if not np.isfinite(b[0, 0]):
                continue
            h = records[s]
            q = trial(s, t, h[h[:, 0] <= t], b, met[t], coef[s], r)
            assert np.isfinite(q).all() and np.all(q[:120, 1:] == q[:120, 1:2])
            f = q.reshape(14, 24, -1)
            truth = obs[i, j]
            n = np.isfinite(truth).sum(1)
            keep = n >= 18
            z[i, j, keep] = (
                np.nansum(f - truth[:, :, None], axis=1)[keep] / n[keep, None]
            )
            daily[i, j, keep, 0] = np.nanmean(truth[keep], axis=1)
            daily[i, j, keep, 1:] = f[keep].mean(1)
    np.savez_compressed(
        HERE / f"buffer-{y}.npz",
        scores=z,
        daily=daily,
        names=names,
        methods=KEYS,
        starts=sun.ISSUES,
    )
    results = {}
    for k, sites in groups.items():
        ix = [names.index(s) for s in sites]
        pair = z[:, ix]
        src = earlier[f"{y}-{k}-all"]["scores"]
        g = results[k] = dict(indicators=events(daily[:, ix]), variants={})
        for b, m in enumerate(KEYS[3:], 3):
            # grade expects seasonal, short and a trial column. Repeat the
            # same two comparisons with the trailing mean replacing short.
            new = grade(pair[..., [0, 1, b]], sites)
            alt = grade(pair[..., [0, 2, b]], sites)
            new["checks"]["smooth"] = alt["checks"]["short"]
            for label in ("scores", "sites"):
                for key, row in new[label].items():
                    row[m] = row.pop("smooth")
                    row["smooth"] = alt[label][key]["short"]
                    if label == "scores":
                        for ref in KEYS[:3]:
                            for metric, value in row[ref].items():
                                assert abs(value - src[key][ref][metric]) < 1e-9
            g["variants"][m] = new
    return results


def inspect(data):
    groups = [g for row in data.values() for g in row.values()]
    for m in KEYS[3:]:
        variants = [g["variants"][m] for g in groups]
        print(
            m,
            "safe counts",
            [sum(q["checks"][k]["safe"] for q in variants) for k in KEYS[:3]],
            "all",
            sum(all(r["safe"] for r in q["checks"].values()) for q in variants),
        )
        for edge in ("-0", "-0.5"):
            pairs = [
                d
                for g in groups
                for k, d in g["indicators"].items()
                if k.endswith(edge)
            ]
            print(
                edge,
                len(pairs),
                sum(d["events"] > 0 for d in pairs),
                sum(
                    d["events"] > 0
                    and all(
                        d[m][k] <= d[ref][k]
                        for k in ("missed", "false")
                        for ref in KEYS[:3]
                    )
                    for d in pairs
                ),
            )
    for y, areas in data.items():
        for k, g in areas.items():
            a = g["variants"]
            q = a["memory"]
            print(
                y,
                k,
                [
                    round(float(a.get(m, q)["scores"]["whole"][m]["rmse"]), 5)
                    for m in KEYS
                ],
                [r["safe"] for r in q["checks"].values()],
            )


if __name__ == "__main__":
    put("buffer-results.json", {str(y): run(y) for y in (2023, 2024, 2026)})
    inspect(read("buffer-results.json"))
