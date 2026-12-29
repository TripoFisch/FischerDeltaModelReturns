"""Separate matched model errors, data coverage and uncertainty scenarios."""

import itertools
import json
import sys

import numpy as np

from drivers import events
from replay_tide import CASES, HERE, PRIOR, TARGET, save
from tidal_scores import get


def flags(obs):
    """Use the gauge alone. Never bridge gaps or treat a real front as a known fault."""
    good = np.isfinite(obs)
    diff = np.diff(obs)
    valid = diff[np.isfinite(diff)]
    spike = np.zeros(len(obs), bool)
    flat = spike.copy()
    if not valid.size:
        return spike, flat, None
    scale = max(1.4826 * float(np.median(abs(valid - np.median(valid)))), 1e-9)
    up = diff[:-1]
    down = diff[1:]
    spike[1:-1] = (
        (np.minimum(abs(up), abs(down)) > 6 * scale)
        & (up * down < 0)
        & (abs(up + down) <= 2 * scale)
    )
    breaks = np.r_[0, np.flatnonzero(diff != 0) + 1, len(obs)]
    for a, b in itertools.pairwise(breaks):
        if b - a >= 17 and good[a]:
            flat[a:b] = True
    return spike, flat, scale


def sensitivity(y, p, x):
    """Bounds are exact for squared loss with a fixed forecast pair."""
    err = (x - y) ** 2 - (p - y) ** 2
    base = float(np.mean(err))
    out = {"delta_mse": base}
    for pct in (3, 10):
        r = abs(y) * pct / 100
        # The quadratic term cancels because both models see the same observation.
        leverage = 2 * (x - p) * r
        shift = float(abs(leverage.mean()))
        radius = float(np.mean(abs(leverage)))
        out[str(pct)] = {
            "offset": [base - shift, base + shift],
            "bounded": [base - radius, base + radius],
        }
    return out


def field(case, arms):
    with np.load(PRIOR / (case + "-observed.npz")) as z:
        y = z["actual"]
        names = z["names"].tolist()
        assert np.all(np.diff(z["t"]) == 900)
    preds = {}
    for a in ["prior", *arms]:
        with get(case, a) as p:
            preds[a] = p["y"]
    out = {}
    raw = json.loads((HERE / (case + "-flags.json")).read_text())
    raw.update({v["site"]: v for v in raw.values() if v["site"] in ("VCU", "OH4")})
    for j, s in enumerate(names):
        v = y[:, j]
        ok = np.isfinite(v)
        spike, flat, scale = flags(v)
        clean = ok & ~spike & ~flat
        n = int(ok.sum())
        row = out[s] = {
            "n": n,
            "missing": len(v) - n,
            "spikes": int(spike.sum()),
            "flat": int(flat.sum()),
            "source": raw[s]["source"],
            "site": raw[s]["site"],
            "scale": scale,
            "held": 2 <= j < 10,
        }
        if n < 24:
            continue
        p = preds["prior"][:, j]
        for a in ["prior", *arms]:
            x = preds[a][:, j]
            result = row[a] = {
                "raw": float(np.sqrt(np.mean((x[ok] - v[ok]) ** 2))),
                "check": float(np.sqrt(np.mean((x[clean] - v[clean]) ** 2)))
                if clean.sum() >= 24
                else None,
            }
            if a != "prior":
                result.update(sensitivity(v[ok], p[ok], x[ok]))
    return out


def summarize(arms):
    rows = {c: field(c, arms) for c in CASES}
    summary = {}
    for group in ("all", "excluded", *TARGET.values()):
        block = [
            x
            for v in rows.values()
            for s, x in v.items()
            if group == "all" or (group == "excluded" and x["held"]) or s == group
        ]
        base = summary[group] = {
            k: sum(x[k] for x in block) for k in ("missing", "n", "spikes", "flat")
        }
        keep = [x for x in block if "prior" in x]
        for a in arms:
            r = base[a] = {}
            for key in ("raw", "check"):
                d = [
                    x[a][key] / x["prior"][key] - 1
                    for x in keep
                    if x[a][key] is not None and x["prior"][key] > 0
                ]
                r[key] = {
                    "pairs": len(d),
                    "mean": float(np.mean(d)),
                    "better": sum(u < -1e-9 for u in d),
                    "worse": sum(u > 1e-9 for u in d),
                }
            for pct in ("3", "10"):
                for kind in ("offset", "bounded"):
                    b = [
                        x[a][pct][kind]
                        for x in keep
                        if abs(x[a]["raw"] / max(x["prior"]["raw"], 1e-9) - 1) > 1e-9
                    ]
                    r[pct + kind] = {
                        "n": len(b),
                        "won": sum(hi < 0 for lo, hi in b),
                        "lost": sum(lo > 0 for lo, hi in b),
                    }
    return rows, summary


def timing():
    from drivers import model_flows

    out = {}
    for c in CASES:
        t, qs, _ = model_flows(c)
        out[c] = {}
        with np.load(HERE / (c + "-usgs.npz")) as z:
            for k, y in zip(z["keys"].tolist(), z["flow"].T, strict=True):
                obs = events(t, y)
                model = events(t, np.where(np.isfinite(y), qs[k], np.nan))
                pairs = sorted(
                    (abs(a - b), i, j)
                    for i, (a, x) in enumerate(obs)
                    for j, (b, w) in enumerate(model)
                    if x == w and abs(a - b) <= 10800
                )
                used = set()
                paired = set()
                errors = []
                for error, i, j in pairs:
                    if i in used or j in paired:
                        continue
                    used.add(i)
                    paired.add(j)
                    errors.append(error / 60.0)
                out[c][k] = {
                    "pairs": len(errors),
                    "within": sum(x <= 15 for x in errors),
                }
    return out


if __name__ == "__main__":
    rows, summary = summarize(sys.argv[1:])
    save("quality-stations.json", rows)
    save("quality-effects.json", {"summary": summary, "crossings": timing()})
    allsites = summary["all"]
    for k in sys.argv[1:]:
        print(k, allsites[k]["raw"], allsites[k]["check"], allsites[k]["3bounded"])
