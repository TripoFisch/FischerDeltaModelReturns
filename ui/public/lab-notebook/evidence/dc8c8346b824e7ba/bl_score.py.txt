"""Identical forecast support, early weekly bounds and late-season event screens."""

import numpy as np
from az_score import exposure, score
from ri_alert import alerts
from ri_model import scores

from bl_path import PRIMARY, estimate
from bl_source import AZ, HZ, calendar, read, sample


def observed_episodes(y, season, pred, truth, dates):
    rows = {k: {} for k in pred if k not in ("last", "mean")}
    if season == "spring":
        outcomes = alerts(y, *sample(y), pred)
        for label, choices in outcomes.items():
            for k, out in rows.items():
                row = choices["median" if k == "base" else k]
                out[label] = {
                    name: row[name]
                    for name in (
                        "n",
                        "dates",
                        "miss",
                        "false",
                        "possible_miss",
                        "possible_false",
                        "warm",
                        "warm_dates",
                        "cool",
                        "unknown",
                        "pass",
                    )
                }
                out[label]["paired"] = row["against"]["median"]
        return rows
    for z in (0, -0.3, 0.3):
        counts = exposure(truth, pred, dates, z)
        for kind, g in counts.items():
            for k, out in rows.items():
                a = g[k]
                keep = all(
                    a["any"][r] <= g["base"]["any"][r] for r in ("miss", "false")
                )
                out[str(z) + "_" + kind] = a | {"pass": keep}
    return rows


def terms(season, y, truth, pred, dates):
    paired = score(truth, pred, dates)
    if season == "spring":
        past = read(f"scores-{y}", HZ)
        for k in ("all", "last"):
            a = paired["scores"]["base"]["daily" if k == "all" else "last"]
            b = past["branches"]["base"][k]
            for zone in ("Feather", "FTA"):
                np.testing.assert_allclose(a[zone], b[zone], rtol=0, atol=1e-10)
            np.testing.assert_allclose(
                a["All"], past["pooled"]["base"][k], rtol=0, atol=1e-10
            )
    else:
        past = read(f"scores-{y}", AZ)["scores"]
        for k in ("daily", "last"):
            for name, prior in (("base", "pulse"), ("full", "air")):
                for zone in ("Feather", "FTA", "All"):
                    np.testing.assert_allclose(
                        paired["scores"][name][k][zone],
                        past[prior][k][zone],
                        rtol=0,
                        atol=1e-10,
                    )
    return paired


def gate(data, events):
    reference = data["scores"]["base"]
    result = {}
    for key, values in events.items():
        if key == "base":
            continue
        temp = []
        for lead in ("daily", "last"):
            r = reference[lead]
            a = data["scores"][key][lead]
            temp.extend(a[k] < r[k] - 1e-10 for k in ("Feather", "FTA"))
            temp.extend(
                (
                    a["All"] <= r["All"] + 1e-10,
                    np.max(np.array(a["stations"]) - np.array(r["stations"])) <= 0.05,
                )
            )
        heat = all(g["pass"] for g in values.values())
        result[key] = {
            "temperature": all(temp),
            "heat": heat,
            "both": heat and all(temp),
        }
    return result


def resilience(y, season, main, dates, truth, valid):
    pair = {k: main[k] for k in ("base", PRIMARY)}
    all_support = np.isfinite(truth) & np.isfinite(np.stack(list(main.values()))).all(0)
    clean = score(truth, pair, dates, all_support & valid)
    removed = []
    windows = ((0, 22), (22, 39)) if season == "spring" else ((0, len(dates)),)
    for start, stop in windows:
        for i in range(start, stop, 7 if season == "spring" else 14):
            last = min(stop, i + (7 if season == "spring" else 14))
            mask = all_support.copy()
            mask[i:last] = False
            a = score(truth, pair, dates, mask)["scores"]
            removed.append(
                {
                    "start": i,
                    "stop": last,
                    "effect": {
                        lead: {
                            k: a[PRIMARY][lead][k] - a["base"][lead][k]
                            for k in ("Feather", "FTA", "All")
                        }
                        for lead in ("daily", "last")
                    },
                }
            )
    clocks = {}
    for mode in ("civil", "embargo", "strict"):
        f, met, models, target, _, t = calendar(
            y, season, "main" if mode == "strict" else mode
        )
        new, info = estimate(f, met, strict=mode == "strict", full=False)
        old = models["base"]
        if old.shape[1] > 3:
            old = old[:, 5:8]
        s = scores(target[:, 5:8], {"base": old, PRIMARY: new[PRIMARY]}, t)
        clocks[mode] = {"support": info["active"], "report": s}
    distinct = {}
    _, idx = np.unique(dates, return_inverse=True)
    for k, v in pair.items():
        station = []
        for i, w in enumerate(np.moveaxis((v - truth) ** 2, 1, 0)):
            m = all_support[:, i]
            count = np.bincount(idx[m])
            total = np.bincount(idx[m], weights=w[m])
            station.append(np.mean(total[count > 0] / count[count > 0]))
        distinct[k] = {
            "All": np.sqrt(np.mean(station)),
            "Feather": np.sqrt(np.mean(station[5:8])),
            "FTA": np.sqrt(station[5]),
        }
    return {"clocks": clocks, "clean": clean, "distinct": distinct, "omitted": removed}
