"""How much later weather is useful, with identical daily measurements?"""

import numpy as np

from air_response import load_year, sun, DAY, background
from air_exchange import read, put, proxy, early
from daily_weather import ORIGINS, NEW, YEARS, archive, WEEK
from air_fortnight import WEEK as EXTRA
from air_everyday import temperatures, change, PARAMS

NAMES = ("seasonal", "short", "direct", "smooth", "discount", "common", "successive")


def historical():
    raw = read("air-history.json")
    x = []
    for y in (2021, 2022):
        t = np.array(early(y))
        a = (
            np.array([proxy(s, raw) for s in t])
            - background(t - DAY / 2) @ PARAMS["air"]
        )
        x.append(np.column_stack((a[:-1], a[1:])))
    z = np.vstack(x)
    r = np.corrcoef(z[np.isfinite(z).all(1)].T)[0, 1]
    assert 0 <= r <= 1
    return r


def air_data(year):
    old = read(f"air-daily-{year}.json")
    new = read(f"air-extra-{year}.json")
    out = {}
    for t in ORIGINS[year]:
        first, late = [r[archive.date(t)] for r in (old, new)]
        assert first["start"] == late["start"] == t
        assert first["source_issue"] == late["source_issue"] == t - 20 * 3600
        if first["complete"] and late["complete"]:
            x = [first["checks"][str(h)]["air"] for h in WEEK] + [
                late["checks"][str(h)]["air"] for h in EXTRA
            ]
            met = np.array(x).reshape(15, 3).mean(axis=1)
            assert np.array_equal(met[:6], temperatures(t, old))
            out[t] = met
    return out


def later(t, met, r):
    clock = t + np.arange(6, 15) * DAY - DAY / 2
    normal = background(clock) @ PARAMS["air"]
    a = met[t] - background(t + np.arange(15) * DAY - DAY / 2) @ PARAMS["air"]
    x = np.zeros((9, 5))
    x[:, 0] = a[6:]
    x[:, 1] = np.convolve(a[4:], np.ones(3) / 3.0, "valid")
    x[:, 2] = a[6:] * r ** np.arange(1, 10)
    if t - DAY in met:
        b = met[t - DAY][7:] - normal[:-1]
        now = a[6:-1]
        x[:-1, 3] = np.where(
            now * b > 0, np.sign(now) * np.minimum(abs(now), abs(b)), 0.0
        )
        x[:-1, 4] = (now + b) * 0.5
    return x


def series(year, r):
    names, groups, inputs, base, obs = load_year(year)
    coeff = read("climate-coefficients.json")
    met = air_data(year)
    eq = [(i, int(t)) for i, t in enumerate(sun.ISSUES) if t in met]
    rows = np.full((len(eq), 12, 14, len(NAMES)), np.nan)
    for index, (i, t) in enumerate(eq):
        extra = later(t, met, r)
        for j, s in enumerate(names):
            row = base[i, j].reshape(336, 6)
            if not np.isfinite(row[0, 0]):
                continue
            prior = inputs[s]
            h = prior[prior[:, 0] <= t]
            short = change(t, h, row, coeff[s], met[t][:6], s).reshape(336, -1)
            full = np.repeat(short[:, 3:], len(NAMES), axis=1)
            full[:, 0] = short[:, 2]
            if (
                s in PARAMS["sites"]
                and np.array_equal(row[:, 4], row[:, 5])
                and np.sum(h[:, 0] > t - DAY) >= 18
            ):
                w = PARAMS["sites"][s]
                rho = w["memory"]
                heat = np.zeros((15, 5))
                for d in range(6, 15):
                    heat[d] = rho * heat[d - 1] + extra[d - 6] * w["gain"]
                pulse = np.stack(
                    [np.interp(sun.HOURS, np.arange(15) * 24.0, col) for col in heat.T],
                    axis=1,
                )
                full[:, 2:] += 0.5 * (rho ** (sun.HOURS / 24.0))[:, None] * pulse
            assert np.array_equal(full[:120, 1:], np.repeat(full[:120, 1:2], 6, axis=1))
            n = np.isfinite(obs[i, j]).sum(1)
            e = np.nansum(full.reshape(14, 24, -1) - obs[i, j, :, :, None], axis=1)
            rows[index, j] = np.where(
                n[:, None] >= 18, e / np.maximum(1, n[:, None]), np.nan
            )
    assert np.array_equal(
        np.isfinite(rows), np.broadcast_to(np.isfinite(rows[..., 0:1]), rows.shape)
    )
    return names, groups, rows, np.array([t for _, t in eq])


def metrics(z):
    a = z[np.isfinite(z[..., 0])]
    return {
        k: dict(
            n=len(x),
            rmse=np.mean(x * x) ** 0.5,
            mae=np.mean(abs(x)),
            p90=np.quantile(abs(x), 0.9),
            bias=x.mean(),
        )
        for k, x in zip(NAMES, a.T, strict=True)
    }


def grade(z, codes):
    scores = {
        name: metrics(z[:, :, d:])
        for name, d in (("whole", 0), ("week2", 7), ("day14", 13))
    }
    leads = [metrics(z[:, :, j]) for j in range(14)]
    sites = {s: metrics(z[:, j]) for j, s in enumerate(codes)}

    checks = {}
    for key in NAMES[2:]:

        def ok(ref):
            changes = [
                scores[b][key][q] < scores[b][ref][q]
                for b in ("whole", "week2")
                for q in ("rmse", "mae")
            ]
            worst = max(
                (v[key]["rmse"] / v[ref]["rmse"] - 1.0, s) for s, v in sites.items()
            )
            end = scores["day14"][key]["rmse"] <= scores["day14"][ref]["rmse"]
            tail = scores["whole"][key]["p90"] <= scores["whole"][ref]["p90"]
            return dict(
                worst=worst,
                gains=changes,
                day14=end,
                tail=tail,
                safe=all(changes) and worst[0] <= 0.05 and end and tail,
            )

        checks[key] = {ref: ok(ref) for ref in NAMES[:2]}
    return dict(scores=scores, leads=leads, sites=sites, checks=checks)


def run():
    r = historical()
    prior = read("weather-daily.json")["results"]
    report = {}
    for y in YEARS:
        names, regions, result, t = series(y, r)
        put(
            f"extra-values-{y}.json",
            dict(
                t=t.tolist(),
                sites=names,
                methods=NAMES,
                errors=np.where(
                    np.isfinite(result), result.astype(object), None
                ).tolist(),
            ),
        )
        for area, sites in regions.items():
            j = [names.index(s) for s in sites]
            for label, support in [
                ("new", np.isin(t, NEW)),
                ("all", np.ones(len(t), bool)),
            ]:
                key = f"{y}-{area}-{label}"
                row = report[key] = grade(result[support][:, j], sites)
                row["starts"] = int(support.sum())
                if row["starts"] == prior[key]["complete"]:
                    for b, v in row["scores"].items():
                        for q, z in v["short"].items():
                            assert abs(z - prior[key]["stats"][b]["decay"][q]) < 1e-9
    put("weather-fortnight.json", dict(correlation=r, groups=report))
    print("earlier persistence", r)
    for a in NAMES[2:]:
        n = sum(
            all(x["safe"] for x in row["checks"][a].values()) for row in report.values()
        )
        means = []
        for b in ("whole", "week2", "day14"):
            v = [x["scores"][b] for k, x in report.items() if k.endswith("-all")]
            means.append(
                round(
                    np.mean([e[a]["rmse"] / e["short"]["rmse"] - 1 for e in v]) * 100, 4
                )
            )
        print(a, n, means)


if __name__ == "__main__":
    run()
