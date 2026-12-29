"""Short-history vector projection at actual PORTS meter clocks and bins."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

from forecast_strait import HOUR, STORE
from meter import calendar, load_case, solve
from operators import projection, train_apply
from score_strait import BANDS
from support_strait import CURRENT_FLOOD, civil, dump, timestamp

HYDRAULIC = ("s06010", "s08010", "s08010_b2")
SITES = (*HYDRAULIC, "s09010", "s09010_b2", "s10010", "s10010_b2")
SHORT = ("gain", "rate", "sides", "area")
WAVES = ("mean", "wave", "nonlinear")


def axis(site):
    a = np.deg2rad(CURRENT_FLOOD[site])
    return np.array([np.sin(a), np.cos(a)])


@lru_cache
def case(key, season):
    m = np.load(season + "-inputs.npz")
    return load_case(m[key], key.split("_")[0])


def hypotheses(t, history, target, terms, source):
    # Only predicted hydraulics and annual tidal basis enter the covariates.
    cols = terms[np.r_[history, target]]
    tests = {
        "mean": np.column_stack(
            [cols[:, 0], cols[:, 1:3].mean(1), cols[:, 3:5].mean(1)]
        ),
        "wave": cols[:, :5],
        "nonlinear": cols,
    }
    if source is not None:
        xt = (np.arange(len(source)) - 4 * 80) / 4
        water, flow = source.T
        assert min(t) > -80 and max(t) <= xt[-1]
        v = np.interp(t, xt, flow)
        a = np.interp(t, xt, np.gradient(flow, xt))
        z = np.interp(t, xt, water)
        for kind in SHORT:
            tests[kind] = projection(t, v, a, z, kind)
    return tests


def paired(key, m, now, hours, gap, day=None):
    t = m["t"]
    site = key.split("_")[0]
    source = None if day is None else np.load(STORE / f"shoal-{day}.npz")[site]
    last = now - gap * HOUR
    history = np.flatnonzero(
        (t > last - 72 * HOUR) & (t <= last) & np.isfinite(m["observed"]).all(1)
    )
    idx = np.flatnonzero((t > now) & (t <= now + hours * HOUR))
    slot = (t[idx] - now - 1) // HOUR
    assert len(np.unique(slot)) == len(slot)
    out = {
        name: np.full((hours, 2), np.nan)
        for name in ("obs", "published", "mixed", *WAVES)
    }
    if day is not None:
        out.update({k: np.full((hours, 2), np.nan) for k in SHORT})
    depth = np.zeros(hours, dtype=bool)
    depth[slot] = m["vertical"][idx] == 1
    out["obs"][slot] = m["observed"][idx]
    out["published"][slot] = m["published"][idx]
    info = {
        "issue": civil(now),
        "history": len(history),
        "targets": len(idx),
        "meter": False,
    }
    earlier = solve(m, now, gap)
    if earlier:
        forecast, _, old_idx = earlier
        np.testing.assert_array_equal(old_idx[slot], idx)
        out["mixed"] = forecast["mixed"][:hours].copy()
        info["meter"] = True
    if len(history) >= 58 and len(idx):
        keep = np.arange(len(history))
        future = np.arange(len(history), len(history) + len(idx))
        # Deliberately never pass future meter readings to the fitting routine.
        observed = m["observed"][history]
        elapsed = (t[np.r_[history, idx]] - now) / HOUR
        for name, x in hypotheses(elapsed, history, idx, m["rate"], source).items():
            metrics = {}
            try:
                out[name][slot] = train_apply(x, observed, keep, future, metrics)
                info[name] = metrics["condition"]
            except ValueError as e:
                info[name] = str(e)
    return out, depth, info


def scores(data, depth, site, include_meter, vertical=False):
    # Missingness and clock selection cannot depend on the candidate.
    flood = axis(site)
    proposals = [k for k in data if k != "obs" and (k != "mixed" or include_meter)]
    bands = {"short": (1, 48)} if data["obs"].shape[1] == 48 else BANDS
    report = {}
    for name, (lo, hi) in bands.items():
        views = {k: x[:, lo - 1 : hi] for k, x in data.items()}
        y = views["obs"]
        mask = np.isfinite(y).all(2)
        for k in proposals:
            mask &= np.isfinite(views[k]).all(2)
        if vertical:
            mask &= depth[:, lo - 1 : hi]
        mask &= (mask.sum(1) >= 0.7 * (hi - lo + 1))[:, None]
        ns = mask.sum(1)
        q = (y @ flood)[mask]
        active = abs(q) > 0.1
        rules = {}
        report[name] = {
            "starts": int((ns > 0).sum()),
            "pairs": int(ns.sum()),
            "active": int(active.sum()),
            "by_launch": ns.tolist(),
            "models": rules,
        }
        if not mask.any():
            continue
        for k in proposals:
            p = views[k]
            diff = np.where(mask[:, :, None], p - y, 0.0)
            energy = np.sum(diff**2, axis=2)
            norm = np.sqrt(energy)
            item = {
                "rmse": float(np.sqrt(energy.sum() / ns.sum())),
                "mae": float(norm.sum() / ns.sum()),
                "flood_bias": float((diff[mask] @ flood).mean()),
                "wrong": float(((p[mask] @ flood) * q <= 0)[active].mean())
                if active.any()
                else None,
            }
            if name == "whole":
                n = ns.sum() - ns
                rest = np.maximum(0.0, energy.sum() - energy.sum(1))
                item["omit_one"] = [
                    float(np.sqrt(s / i)) if i > 0 else None for s, i in zip(rest, n)
                ]
            rules[k] = item
    if include_meter and "whole" in report:
        decisions = {}
        eligible = all(b["starts"] >= 4 for b in report.values())
        if eligible:
            for k in proposals:
                if k == "mixed":
                    continue
                change = {
                    b: q["models"][k]["rmse"] / q["models"]["mixed"]["rmse"] - 1
                    for b, q in report.items()
                }
                ref = report["whole"]["models"]["mixed"]
                v = report["whole"]["models"][k]
                fail = max(a - b for a, b in zip(v["omit_one"], ref["omit_one"]))
                ok = (
                    v["wrong"] is not None
                    and ref["wrong"] is not None
                    and v["wrong"] <= ref["wrong"]
                    and max(change[h] for h in ("whole", "week2")) <= -0.01
                    and max(change[h] for h in ("short", "day14")) <= 0
                )
                decisions[k] = {
                    "change": change,
                    "passing": bool(ok),
                    "worst_deletion_m_s": fail,
                }
        report["comparisons"] = decisions
    return report


def aggregate(panel):
    items = [
        row["whole"]
        for row in panel.values()
        if "whole" in row and row["whole"]["starts"] >= 4
    ]
    if not items:
        return {}
    return {
        "bins": len(items),
        "mean_rmse": {
            k: float(np.mean([r["models"][k]["rmse"] for r in items]))
            for k in items[0]["models"]
        },
    }


def run(label, hydraulic):
    known = "develop" if label == "2023" else "transfer"
    tag = "shoal" if hydraulic else "waves"
    horizon = 48 if label == "archive" else 336
    if hydraulic:
        days = json.loads(Path(f"operators-{label}.json").read_bytes())["days"]
        times = [timestamp(d) + 9 * HOUR for d in days]
        signed = np.load(STORE / f"operators-{label}-velocity.npz")
        np.testing.assert_array_equal(np.array(days), signed["dates"])
    else:
        times = calendar(known)
    output = {}
    all_traces = {"launch": np.array(times)}
    for delay in (1, 5):
        checks = {}
        groups = {"matched": {}, "depth": {}, "short_history": {}}
        if not hydraulic:
            groups["spaced"] = {}
        for key in HYDRAULIC if hydraulic else SITES:
            m = case(key, known)
            if m is None:
                checks[key] = "meter unavailable"
                continue
            rows = [
                paired(key, m, now, horizon, delay, days[j] if hydraulic else None)
                for j, now in enumerate(times)
            ]
            checks[key] = [r[2] for r in rows]
            src = {k: np.stack([r[0][k] for r in rows]) for k in rows[0][0]}
            depth = np.stack([r[1] for r in rows])
            site = key.split("_")[0]
            if key == "s06010" and hydraulic:
                projection_old = signed[f"extended_rate{delay}"][:, :, 0]
                np.testing.assert_allclose(
                    src["rate"] @ axis(site), projection_old, rtol=0, atol=1e-11
                )
            for sub, panel in groups.items():
                data = src
                support = depth
                if sub == "spaced":
                    data = {k: a[::5] for k, a in src.items()}
                    support = depth[::5]
                panel[key] = scores(
                    data, support, site, sub != "short_history", sub == "depth"
                )
            for k, x in src.items():
                all_traces[f"{delay}_{key}_{k}"] = x
            all_traces[f"{delay}_{key}_depth"] = depth
        summary = {k: aggregate(rows) for k, rows in groups.items()}
        output[str(delay)] = {"audit": checks, **groups, "average": summary}
        print(tag, label, delay, "averages", summary["matched"], flush=True)
    np.savez_compressed(STORE / f"{tag}-{label}.npz", **all_traces)
    dump(f"{tag}-{label}", output)


def test_two_components():
    t = np.arange(72)
    x = np.column_stack([np.ones(72), np.sin(t * 0.3), np.cos(t * 0.3)])
    y = np.column_stack([x[:, 1] + 3 * x[:, 2], 2 - x[:, 1]])
    test = train_apply(x, y[:58], np.arange(58), np.arange(58, 72), {})
    np.testing.assert_allclose(test, y[58:], atol=1e-12)


if __name__ == "__main__":
    for group in ("2023", "2024", "archive"):
        run(group, True)
        if group != "archive":
            run(group, False)
