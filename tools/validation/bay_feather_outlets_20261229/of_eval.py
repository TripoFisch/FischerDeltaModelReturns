"""Select once on the earlier season, then test unchanged alternatives."""

from __future__ import annotations

import sys

import numpy as np
from hp_measures import event, metric
from hp_sources import DISJOINT
from hp_sources import HERE as HP
from hp_sources import read as reference
from prepare_spawn import times
from source_hours import DAY, stamp

from of_balance import HOT, date
from of_fetch import read, save
from of_inputs import CASES, UPSTREAM, issue
from of_models import ROUTES, catalog, model, route

SITES = ("FTA", "FOW", "GRL")
HIGH = reference("seasonal", HP)["cut"][3][1]


def score(predicted, actual, valid):
    d = predicted - actual
    ok = np.isfinite(d) & valid
    return {
        "all": metric(d, ok),
        "end": metric(d[:, :, -1], ok[:, :, -1]),
        "separate": metric(d[list(DISJOINT)], ok[list(DISJOINT)]),
    }


def alerts(x, y, h, z, flow, q, ok, valid):
    out = {}
    for label, cut in (("warm", 17.5), ("hot", 20.5)):
        a = x > cut
        b = y > cut
        u = (h > cut).sum(-1) >= 6
        v = (z > cut).sum(-1) >= 6
        combined = ok & np.isfinite(flow + q)
        out[label] = {
            "daily": event(a, b, ok),
            "six": event(u, v, valid),
            "joint": event(a & (flow > HIGH), b & (q > HIGH), combined),
            "clear": event(a, b, valid & (abs(y - cut) > 0.3)),
        }
    return out


def report(t, cycle, f, obs):
    y = obs["temp"][:, 5:8]
    z = obs["hourly"][:, 5:8]
    clean = obs["clean"][:, 5:8]
    h = np.broadcast_to(t[..., None] + cycle, z.shape)
    assert np.allclose(h.mean(-1), t, equal_nan=True)
    out = {}
    for i, site in enumerate((*SITES, "all")):
        idx = [i] if i < 3 else [0, 1, 2]
        v = np.isfinite(y[:, idx] + t[:, idx])
        out[site] = {
            "daily": score(t[:, idx], y[:, idx], v),
            "clean": score(t[:, idx], y[:, idx], clean[:, idx]),
            "hourly": score(h[:, idx], z[:, idx], v[..., None]),
        }
        if i == 3:
            continue
        ready = v[:, 0]
        # Only Gridley has the matching downstream gauge.
        flow = f["flow"] if i == 2 else np.full_like(f["flow"], np.nan)
        out[site].update(
            alerts(
                t[:, i],
                y[:, i],
                h[:, i],
                z[:, i],
                flow,
                obs["flow"][:, 3],
                ready,
                ready & clean[:, i],
            )
        )
    return out


def book(f, obs):
    y = obs["temp"][:, 5:8]
    candidates = {}
    for k, args in catalog():
        d, m = model(f, *args)
        x = f["branch"][:, 0] + d
        v = np.isfinite(x + y[:, 0])
        candidate = {
            "daily": metric(x - y[:, 0], v),
            "day14": metric(x[:, -1] - y[:, 0, -1], v[:, -1]),
            "alterable": int((v & m).sum()),
            "routes": {},
        }
        for r in ROUTES:
            z = route(f, d, r)[:, 1:] - y[:, 1:]
            candidate["routes"][r] = metric(z, np.isfinite(z))
        candidates[k] = candidate
    return candidates


def choose(table):
    source = min(table, key=lambda k: (table[k]["daily"]["rmse"], k))
    routes = table[source]["routes"]
    dest = min(routes, key=lambda k: (routes[k]["rmse"], k))
    return {"method": source, "route": dest}


def methods(f, selection):
    args = dict(catalog())[selection["method"]]
    d, _m = model(f, *args)
    allm = {k: f[k] for k in ("branch", "mean", "hold")}
    for r in ROUTES:
        allm[r] = route(f, d, r)
    return allm


def hindsight(f, target):
    b = f["branch"]
    obs = target["temp"][:, 5:8]
    delta = obs[:, 0] - b[:, 0]
    lag = np.pad(delta[:, :-1], ((0, 0), (1, 0)), constant_values=np.nan)
    out = {}
    for j in (1, 2):
        e = obs[:, j] - b[:, j]
        rows = {}
        for place, z in (("concurrent", delta), ("previous", lag)):
            v = np.isfinite(e + z)
            # The last two contributions may offset each other.
            rows[place] = {
                "paired": metric(-e, v),
                "measured_instead": metric(z - e, v),
                "from_FTA_mse": (z[v] ** 2).mean(),
                "remaining_mse": ((e[v] - z[v]) ** 2).mean(),
                "cross_term": (2 * z[v] * (e[v] - z[v])).mean(),
            }
        out[SITES[j]] = rows
    return out


def hotdays(y, f, paths, obs):
    if y not in HOT:
        return []
    t = times(y)
    cutoff = t[:, None] + DAY * np.arange(1, 15)
    out = []
    for day in HOT[y]:
        count = stamp(f"{y}-06-{day}")
        i, j = np.where(cutoff == count)
        keep = np.isfinite(
            obs["flow"][i, 3, j]
            + f["flow"][i, j]
            + obs["temp"][i, 7, j]
            + f["branch"][i, 2, j]
        )
        i = i[keep]
        j = j[keep]
        seen = obs["temp"][i, 7, j]
        q = obs["flow"][i, 3, j]
        item = {
            "end": date(count),
            "pairs": len(i),
            "lead": (j + 1).tolist(),
            "paths": {},
        }
        if len(i):
            assert np.allclose(seen, seen[0]) and np.allclose(q, q[0])
            item.update(
                {
                    "temp": seen[0],
                    "flow": q[0],
                    "flow_predicted": f["flow"][i, j].tolist(),
                    "complete": bool(
                        obs["clean"][i, 7, j].all() and obs["clean_flow"][i, 3, j].all()
                    ),
                }
            )
            for k, x in paths.items():
                v = x[i, 2, j]
                alerted = (v > 20.5) & (f["flow"][i, j] > HIGH)
                item["paths"][k] = {
                    "forecast": v.tolist(),
                    "joint_leads": (j[alerted] + 1).tolist(),
                    "temperature_leads": (j[v > 20.5] + 1).tolist(),
                }
        out.append(item)
    return out


def diagnostics(f, obs, selection):
    args = dict(catalog())[selection["method"]]
    anchor = f["branch"][:, 0]
    y = obs["temp"][:, 5]
    out = {}
    for name in UPSTREAM:
        d, m = model(f, *args, sensor=name)
        v = m & np.isfinite(anchor + y)
        out[name] = {
            "matched": int(v.sum()),
            "control": metric(anchor - y, v),
            "trial": metric(anchor + d - y, v),
        }
    return out


def gate(main, chosen):
    alt = main[chosen]
    b = main["branch"]
    fail = []
    missing = []
    for k in SITES:
        x, y = alt[k], b[k]
        for mode in ("daily", "hourly", "clean"):
            for lead in ("all", "end"):
                a, c = x[mode][lead], y[mode][lead]
                if not a or not c:
                    missing.append([k, mode, lead])
                    continue
                assert a["n"] == c["n"]
                for goal in ("rmse", "mae"):
                    if a[goal] >= c[goal]:
                        fail.append([k, mode, lead, goal])
        for screen in ("hot", "warm"):
            for label in ("daily", "six", "clear", "joint"):
                if k != "GRL" and label == "joint":
                    continue
                a, c = x[screen][label], y[screen][label]
                if not a or not c:
                    missing.append([k, screen, label])
                    continue
                assert a["n"] == c["n"]
                if not a["observed"]:
                    missing.append([k, screen, label, "positive"])
                for goal in ("miss", "false"):
                    if a[goal] > c[goal]:
                        fail.append([k, screen, label, goal])
    return {"rule_failures": fail, "unknown": missing, "pass": not fail and not missing}


def run(y):
    if y == 2026:
        from of_lock import selected

        selected()
    f, truth = issue(y)
    table = book(f, truth)
    pick = choose(table) if y == 2023 else read("selection")
    if y == 2023:
        save("selection", pick)
    name = pick["route"]
    paths = methods(f, pick)
    main = {
        k: report(x, 0 if k in ("hold", "mean") else f["cycle"], f, truth)
        for k, x in paths.items()
    }
    stress = {}
    for variant in CASES[1:]:
        p, o = issue(y, variant)
        methods0 = methods(p, pick)
        stress[variant] = {
            k: report(methods0[k], p["cycle"], p, o) for k in ("branch", name)
        }
        stress[variant]["gate"] = gate(stress[variant], name)
    ledger = {"choice": pick, "cases": table}
    evaluation = {
        "year": y,
        "main": main,
        "stress": stress,
        "proxy": diagnostics(f, truth, pick),
        "gate": gate(main, name),
        "high_flow": HIGH,
        "truncations": len(times(y)),
    }
    save(f"trials-{y}", ledger)
    save(f"scores-{y}", evaluation)
    save(
        f"diagnostics-{y}",
        {"hindsight": hindsight(f, truth), "episodes": hotdays(y, f, paths, truth)},
    )
    print(y, pick, len(evaluation["gate"]["rule_failures"]))


if __name__ == "__main__":
    run(int(sys.argv[1]))
