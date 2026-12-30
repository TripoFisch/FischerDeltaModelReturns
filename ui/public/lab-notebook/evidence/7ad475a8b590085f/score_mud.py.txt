"""Matched retrospective checks of the frozen regional optical proxy relations."""

import json
import sys
import tomllib
from pathlib import Path

import numpy as np
from analyze import screen, unpack
from replay import DATES, MODES, REFERENCE, ROOT, TRIALS, digest

HALVES = {"all": slice(None), "early": slice(None, 672), "late": slice(672, None)}


def archive(folder, date, ref):
    rows = []
    for s in ("RVB", "HOL"):
        key = date + "-" + s + ".json"
        p = folder / "web" / key
        if digest(p) != ref["receipts"][key]["sha256"]:
            raise ValueError("Public observations changed")
        rows.extend(json.loads(p.read_bytes()))
    return rows


def optics(spec, rows, ticks):
    unit = spec["parameter"].split("_")[-1].upper()
    relation = spec["relation"]
    data, counts = screen(
        unpack(rows, spec["site"], 27 if unit == "NTU" else 221), ticks, unit
    )
    estimates = 10 ** relation["b"] * data ** relation["a"]
    past = np.flatnonzero(np.isfinite(estimates[:100]))
    latest = estimates[past[-1]] if len(past) else None
    details = {
        "unit": unit,
        "coverage": counts,
        "relation": relation,
        "hold_age_minutes": int(15 * (99 - past[-1])) if len(past) else None,
        "hold_value": latest,
        "measured": int(np.isfinite(data[100:]).sum()),
        "largest_raw": float(np.nanmax(data[100:]))
        if np.isfinite(data[100:]).any()
        else None,
    }
    return estimates[100:], details


def errors(model, obs):
    mask = np.isfinite(obs)
    e = model[mask] - obs[mask]
    if not len(e):
        return {"n": 0}
    return {
        "n": len(e),
        "bias": e.mean(),
        "mae": abs(e).mean(),
        "rmse": np.sqrt((e**2).mean()),
        "mean_obs": obs[mask].mean(),
        "mean_model": model[mask].mean(),
    }


def tidal(model, obs, minutes):
    mask = np.isfinite(obs)
    if mask.mean() < 0.75:
        return None
    a, b = model[mask], obs[mask]
    w = np.exp(-2j * np.pi * 15 * np.flatnonzero(mask) / minutes) * 2 / len(a)
    x, y = (a - a.mean()) @ w, (b - b.mean()) @ w
    supported = bool(abs(x) > 0.10 * a.std() and abs(y) > 0.10 * b.std())
    return {
        "amplitude": abs(x),
        "measured": abs(y),
        "complex_error": abs(x - y),
        "model_sd": a.std(),
        "measured_sd": b.std(),
        "supported": supported,
        "delay_minutes": -np.angle(x * y.conjugate()) * minutes / (2 * np.pi)
        if supported
        else None,
    }


def blocks(model, obs):
    """Exact block decomposition with counts before and after eligibility checks."""
    all_rows = []
    for start in range(0, len(model) - 99, 100):
        q = slice(start, start + 100)
        ix = np.isfinite(obs[q])
        if ix.sum() < 90:
            continue
        m, y = model[q][ix], obs[q][ix]
        a, b = m - m.mean(), y - y.mean()
        all_rows.append(
            {
                "start": start,
                "n": int(ix.sum()),
                "base": len(m) * (m.mean() - y.mean()) ** 2,
                "simulated": a @ a,
                "measured": b @ b,
                "fast": (a - b) @ (a - b),
                "cross": a @ b,
            }
        )
    result = {}
    for group in HALVES:
        selected = [
            v
            for v in all_rows
            if group == "all" or (v["start"] + 50 <= 672) == (group == "early")
        ]
        if not selected:
            continue
        n, base, m, o, fast, cross = [
            sum(r[k] for r in selected)
            for k in ("n", "base", "simulated", "measured", "fast", "cross")
        ]
        if not np.isclose(fast, m + o - 2 * cross):
            raise ValueError("Block identity")
        result[group] = {
            "n": n,
            "blocks": len(selected),
            "fast_sse": fast,
            "mean_sse": base,
            "fast_rmse": np.sqrt(fast / n),
            "simulated_rms": np.sqrt(m / n),
            "observed_rms": np.sqrt(o / n),
            "correlation": cross / np.sqrt(m * o) if min(m, o) > 0 else None,
            "change_vs_flat": (fast - o) / (base + o) if base + o > 0 else None,
        }
    return result


def evaluate(model, obs):
    return {
        "error": {k: errors(model[v], obs[v]) for k, v in HALVES.items()},
        "blocks": blocks(model, obs),
        "tide": tidal(model, obs, 745),
        "twice": tidal(model, obs, 372.5),
    }


def decomposition(y):
    """Two equally weighted orderings, with a separately reported interaction."""
    passive = y["passive"]
    no, local, other, both = [y[k] for k in ("neither", "local", "remote", "both")]
    here = 0.5 * ((local - no) + (both - other))
    distant = 0.5 * ((other - no) + (both - local))
    if not np.allclose(passive + (no - passive) + here + distant, both, atol=1.0e-9):
        raise ValueError("Unclosed intervention")
    return {
        "passive": passive,
        "deposition": no - passive,
        "local_return": here,
        "remote_return": distant,
        "control": both,
        "interaction": both - local - other + no,
        "local_if_no_remote": local - no,
        "local_with_remote": both - other,
    }


def proximity(scores, group):
    """Conditional on settling everywhere, local return off throughout."""
    values = {key: r["blocks"][group]["fast_sse"] for key, r in scores.items()}
    none, near, far, remote = [
        values[k] for k in ("neither", "adjacent", "distant", "remote")
    ]
    a = 0.5 * ((near - none) + (remote - far))
    b = 0.5 * ((far - none) + (remote - near))
    if not np.isclose(a + b + none, remote):
        raise ValueError("Contribution sum")
    return {
        "neither": none,
        "adjacent_return": a,
        "distant_return": b,
        "remote": remote,
        "interaction": remote - near - far + none,
        "start_with_others": remote - values["omit_start"],
        "end_with_others": remote - values["omit_end"],
    }


def increments(model, obs, trace, vol):
    """Direct step budget, distinct from the history of the grains."""
    if not np.allclose(trace[2::3, 4] * 1000 / vol[2::3], model, rtol=1e-5, atol=1e-6):
        raise ValueError("Channel mean and stock disagree")
    direct = (trace[:, 0] - trace[:, 1]) * 1000 / vol
    bed = direct.reshape(-1, 3).sum(axis=1)[1:]
    change = np.diff(model)
    truth = np.diff(obs)
    keep = np.isfinite(truth)
    q, b, d = change[keep], bed[keep], truth[keep]
    water = q - b

    def rms(a):
        return np.sqrt(np.mean(a**2))

    return {
        "n": len(q),
        "model": rms(q),
        "measured": rms(d),
        "bed": rms(b),
        "nonbed": rms(water),
        "bed_and_nonbed_correlation": np.corrcoef(b, water)[0, 1]
        if b.std() * water.std() > 0
        else None,
        "bed_error_covariance": np.mean(b * (q - d)),
        "nonbed_error_covariance": np.mean(water * (q - d)),
        "total_error_rmse": rms(q - d),
        "without_bed_error_rmse": rms(water - d),
        "local_erosion_quarters": int(
            (trace[:, 0].reshape(-1, 3).sum(axis=1) > 0).sum()
        ),
    }


def build(folder, orig, date, modes):
    ref = json.loads(REFERENCE.read_bytes())
    issue = ref["inputs"][date]["issue"]
    records = archive(orig, date, ref)
    config = tomllib.loads((ROOT / "regions/sf-bay-delta/dsm2.toml").read_text())
    specs = config["sediment_checks"]
    sims = {}
    traces = {}
    books = {}
    for mode in modes:
        base = folder / (date + "-" + mode)
        state = np.load(base.with_suffix(".npz"))
        sims[mode] = state["ssc"].astype(float)
        traces[mode] = state["trace"]
        books[mode] = json.loads(base.with_suffix(".json").read_bytes())
        assert books[mode]["issue"] == books["both"]["issue"]
        assert books[mode]["closure"]["relative_error"] < 1e-7
        assert state["sites"].tolist() == [x["site"] for x in specs]
        ticks = np.arange(issue - 99 * 900, ref["inputs"][date]["last"] + 1, 900)
        np.testing.assert_array_equal(state["times"], ticks[100:])
    data = {}
    for index, spec in enumerate(specs):
        site = spec["site"]
        obs, details = optics(spec, records, ticks)
        prior = ref["results"][date][site]["historical"]
        assert details["measured"] == prior["optical"]["observed"]
        scores = {k: evaluate(a[:, index], obs) for k, a in sims.items()}
        if details["hold_value"] is not None:
            scores["hold"] = evaluate(np.full(len(obs), details["hold_value"]), obs)
        row = {"observations": details, "scores": scores}
        if "all" in scores["both"]["blocks"]:
            actual = scores["both"]["blocks"]["all"]["change_vs_flat"]
            np.testing.assert_allclose(
                actual, -prior["sediment"]["all"]["gain_over_flat"], atol=1e-9
            )
            row["effects"] = {}
            for group in scores["both"]["blocks"]:
                row["effects"][group] = decomposition(
                    {k: v["blocks"][group]["fast_sse"] for k, v in scores.items()}
                )
            if "omit_end" in scores:
                row["proximity"] = {
                    group: proximity(scores, group)
                    for group in scores["both"]["blocks"]
                }
        if site == "HOL":
            vol = np.load(folder / (date + "-volume.npy"))
            row["increments"] = {
                k: increments(sims[k][:, index], obs, t, vol) for k, t in traces.items()
            }
            parts = decomposition({k: a[:, index] for k, a in sims.items()})
            row["split_rms"] = {
                k: blocks(a, obs)["all"]["simulated_rms"] for k, a in parts.items()
            }
        data[site] = row
    return {"sites": data, "ledger": books}


def aggregate(data, modes):
    site_names = data[DATES[0]]["sites"]
    result = {}
    for mode in modes:
        grouped = {}
        losses = []
        hol_wins = 0
        for d in DATES:
            for station in site_names:
                scores = data[d]["sites"][station]["scores"]
                test = scores[mode]
                base = scores["both"]
                if not base["error"]["all"]["n"]:
                    continue
                if (
                    station == "HOL"
                    and all(
                        test["error"]["all"][k] < base["error"]["all"][k]
                        for k in ("mae", "rmse")
                    )
                    and test["blocks"]["all"]["fast_sse"]
                    < base["blocks"]["all"]["fast_sse"]
                ):
                    hol_wins += 1
                if any(
                    test["error"]["all"][k] > 1.01 * base["error"]["all"][k]
                    for k in ("mae", "rmse")
                ):
                    losses.append(d + " " + station)
        for part in HALVES:
            means = {}
            for station in site_names:
                rows = [
                    data[d]["sites"][station]["scores"][mode]["error"][part]
                    for d in DATES
                ]
                rows = [r for r in rows if r["n"]]
                if rows:
                    means[station] = {
                        metric: float(np.mean([r[metric] for r in rows]))
                        for metric in ("mae", "rmse")
                    }
            grouped[part] = dict(
                by_site=means,
                **{k: np.mean([r[k] for r in means.values()]) for k in ("mae", "rmse")},
            )
        result[mode] = {
            "grouped": grouped,
            "regressions": losses,
            "holland_wins": hol_wins,
        }
    for mode in modes:
        s = result[mode]
        s["passes"] = (
            mode in TRIALS
            and not s["regressions"]
            and s["holland_wins"] == 3
            and all(
                bool(s["grouped"][part][k] < result["both"]["grouped"][part][k])
                for part in HALVES
                for k in ("mae", "rmse")
            )
        )
    return result


def display(data, summary):
    for date, r in data.items():
        hol = r["sites"]["HOL"]
        print(
            date,
            hol["observations"]["measured"],
            "blocks",
            hol["scores"]["both"]["blocks"]["all"]["blocks"],
        )
        for mode, m in hol["scores"].items():
            e = m["error"]["all"]
            b = m["blocks"]["all"]
            print(
                mode,
                *[
                    round(x, 3)
                    for x in (
                        e["mean_model"],
                        e["mean_obs"],
                        e["rmse"],
                        e["mae"],
                        b["simulated_rms"],
                        b["observed_rms"],
                        b["fast_rmse"],
                        b["change_vs_flat"],
                    )
                ],
            )
        print("effect", {k: round(v, 2) for k, v in hol["effects"]["all"].items()})
        print("route", {k: round(v, 4) for k, v in hol["increments"]["both"].items()})
    for mode, v in summary.items():
        print(
            mode,
            *[
                round(v["grouped"][part][k], 4)
                for part in HALVES
                for k in ("mae", "rmse")
            ],
            v["holland_wins"],
            len(v["regressions"]),
            v["passes"],
        )


if __name__ == "__main__":
    folder, orig, dest = map(Path, sys.argv[1:4])
    modes = tuple(sys.argv[4:]) or MODES
    data = {d: build(folder, orig, d, modes) for d in DATES}
    summary = aggregate(data, modes)
    (dest / "results.json").write_text(
        json.dumps(data, separators=(",", ":"), allow_nan=False) + "\n"
    )
    (dest / "summary.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n"
    )
    display(data, summary)
