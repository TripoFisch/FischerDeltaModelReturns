"""Independent 336-hour reconstruction of the extended option and safety checks."""

import numpy as np
from spring_test import inputs, cycle, grade
from thermal_peaks import resolved
from air_everyday import change, fish
from air_exchange import read, put, sun
from climate_score import load_year
from extended_heat import air_data, later
from weather_reproduce import YEARS, SHIFTS, lib
from air_everyday import PARAMS
from weather_stress import ranges


def one(y):
    models = inputs()
    coeff = read("climate-coefficients.json")
    weather = air_data(y)
    raw = read(f"air-daily-{y}.json")
    extra = read(f"air-extra-{y}.json")
    archived = read(f"extra-values-{y}.json")
    assert archived["methods"][3] == "smooth"
    observed = np.array(archived["errors"], dtype=float)
    for k in raw:
        raw[k]["checks"].update(extra[k]["checks"])
    names, groups, data, base, obs = load_year(y)
    assert np.array_equal(archived["t"], sun.ISSUES)
    assert names == archived["sites"]
    n = np.isfinite(obs).sum(-1)
    difference = 0.0
    count = changes = 0
    new = np.full_like(obs, np.nan)
    case = np.full((3, *obs.shape[:3], 2), np.nan)
    old = new.copy()
    for i, ts in enumerate(sun.ISSUES):
        t = int(ts)
        short, long = cycle(t, raw)
        flux = later(t, weather, 0.0)[:, 1]
        for j, s in enumerate(names):
            b = base[i, j].reshape(336, 6)
            if not np.isfinite(b[0, 0]):
                continue
            count += 1
            h = data[s]
            h = h[h[:, 0] <= t, :2]
            suspect = not np.array_equal(b[:, 4], b[:, 5])
            for k, delta in enumerate(SHIFTS):
                kw = dict(
                    solar=b[:, 5] + delta,
                    cycles=b[:, 2] + delta,
                    suspect=suspect,
                    replay=True,
                )
                recent = h + [0.0, delta]
                a = lib.predict(*models[s], short, recent, t, **kw)
                v = lib.predict(*models[s], long, recent, t, **kw)
                np.testing.assert_array_equal(a[:120], v[:120])
                issued = np.stack((a, v), axis=-1).reshape(14, 24, 2)
                residual = np.nansum(issued - obs[i, j, :, :, None], axis=1)
                case[k, i, j] = np.where(
                    n[i, j, :, None] >= 18,
                    residual / np.maximum(1, n[i, j, :, None]),
                    np.nan,
                )
                if k:
                    continue
                old[i, j], new[i, j] = a.reshape(14, 24), v.reshape(14, 24)
                changes += int(abs(v - a).max() > 1.0e-9)
                # Independently add the late-only impulse to the frozen short series.
                before = change(t, h, b, coeff[s], weather[t][:6], s).reshape(336, 4)[
                    :, 3
                ]
                expected = before.copy()
                if (
                    s in PARAMS["sites"]
                    and not suspect
                    and (h[:, 0] > t - 86400).sum() >= 18
                ):
                    w = PARAMS["sites"][s]
                    rate = w["memory"]
                    pulse = np.zeros(15)
                    for day in range(6, 15):
                        pulse[day] = rate * pulse[day - 1] + w["gain"] * flux[day - 6]
                    expected += (
                        0.5
                        * rate ** (sun.HOURS / 24.0)
                        * np.interp(sun.HOURS, np.arange(15) * 24.0, pulse)
                    )
                difference = max(
                    difference, abs(expected - v).max(), abs(before - a).max()
                )
    assert difference < 1.0e-9
    np.testing.assert_allclose(observed[..., [1, 3]], case[0], atol=1.0e-9, rtol=0)
    truth = np.where(n >= 18, np.nansum(obs, -1) / np.maximum(n, 1), np.nan)
    out = dict(maximum=difference, n=count, changes=changes, groups={})
    for k, sites in groups.items():
        ix = [names.index(s) for s in sites]
        g = out["groups"][k] = dict(
            shifts={str(q): grade(case[j][:, ix], sites) for j, q in enumerate(SHIFTS)}
        )
        y0 = obs[:, ix]
        block = np.stack([old[:, ix], old[:, ix], old[:, ix], new[:, ix]], axis=-1)
        good = np.isfinite(y0).all(-1)
        g["complete"] = resolved(y0[good], block[good])
        # Retain only the named short and extended comparisons from this
        # two-model check. Reuse the indicator calculation's final columns.
        for rec in (g["complete"]["models"], *g["complete"]["exposure"].values()):
            a, b = rec["seasonal"], rec["decay"]
            rec.clear()
            rec.update(short=a, smooth=b)
        g["ranges"] = {}
        for label, mean in [("short", old), ("smooth", new)]:
            r, mask = ranges(sun.ISSUES, mean[:, ix].mean(3), truth[:, ix])
            g["ranges"][label] = r
        rows = []
        for i, ts in enumerate(sun.ISSUES):
            point = {}
            for j in ix:
                series = case[0, i, j]
                point[names[j]] = dict(
                    errors=[
                        np.r_[0.0, 0.0, row].tolist()
                        if np.isfinite(row).all()
                        else None
                        for row in series
                    ]
                )
            rows.append(dict(t=int(ts), series=point))
        g["indicators"] = fish(y, k, rows)
        for v in g["indicators"].values():
            for a in v.values():
                for b in a.values():
                    m = b["rows"]
                    b["rows"] = dict(short=m["seasonal"], smooth=m["decay"])
        if k == "interior" and y in (2026, 2024):
            from weather_bands import bands

            i, d, v, lo, hi, *_ = bands(
                np.stack([old[:, ix], new[:, ix]], axis=-1).mean(-2), truth[:, ix]
            )
            use = i // 14 == (2 if y == 2026 else 6)
            g["spell"] = dict(
                n=use.sum(),
                below=np.sum(v[use] < lo[use, 0]),
                above=np.sum(v[use] > hi[use, 0]),
            )
    return out


if __name__ == "__main__":
    results = {}
    for y in YEARS:
        x = results[y] = one(y)
        print(
            y, x["n"], x["changes"], x["maximum"], x["groups"]["interior"].get("spell")
        )
    put("full-thermal.json", results)
    groups = [g for r in results.values() for g in r["groups"].values()]
    print(
        "stress",
        [
            (s, sum(g["shifts"][str(s)]["checks"]["short"]["safe"] for g in groups))
            for s in SHIFTS
        ],
    )
    for name in ("raw", "away"):
        pairs = [
            r[name]["rows"]
            for g in groups
            for b in g["indicators"].values()
            for r in b.values()
        ]
        print(
            name,
            sum(
                all(p["smooth"][m] <= p["short"][m] for m in ("missed", "false"))
                for p in pairs
            ),
        )
    z = [
        (g["ranges"]["short"][k], g["ranges"]["smooth"][k])
        for g in groups
        for k in ("all", "week2")
    ]
    print(
        "bands",
        sum(
            b["score"] < a["score"]
            and b["width"] < a["width"]
            and 0.75 <= b["coverage"] <= 0.85
            for a, b in z
        ),
        min(b["coverage"] for a, b in z),
        max(b["coverage"] for a, b in z),
    )
