"""Check local hydraulic coherence, then impose an explicit forecast horizon."""

import argparse
import json
from unittest.mock import patch

import numpy as np

from grant_direction import shifted, turns
from grant_inputs import HERE, SITES, WINDOWS, digest, grid, readings
from grant_mechanism import fit, measure
from grant_run import receipt, save

NEW = {"odm": "11312968", "byron": "11313315"}
PLANS = {
    "intake-plan.md": "c7a1b7d010c8f13affbb331ed9984225a6c3c0209ddf22be97d0210320827648",
    "lead-plan.md": "5787648816a40d757b9447700ab2f8ccc2638de5c346935b976425465e7187c4",
}
N = 14 * 96


def close_events(x, y):
    actual, g = turns(y)
    model, h = turns(x)
    assert np.array_equal(g, h)
    hits = 0
    for s in (-1, 1):
        b = model[s * x[model] > 0]
        j = 0
        for i in actual[s * y[actual] > 0]:
            while j < len(b) and b[j] < i - 1:
                j += 1
            if j < len(b) and b[j] <= i + 1 and g[b[j]] == g[i]:
                hits += 1
                j += 1
    return {"miss": len(actual) - hits, "false": len(model) - hits}


def last_two_weeks(data):
    return ({k: v[:N] for k, v in data.items()}, {k: v[-N:] for k, v in data.items()})


def score(blocks, models, baseline):
    (u, x), (v, z) = blocks
    a = np.isfinite(x)
    b = np.isfinite(z)
    for k in models:
        a &= np.isfinite(u[k]).all(1)
        b &= np.isfinite(v[k]).all(1)
    support = {"train": a.sum(), "verify": b.sum()}
    if min(a.sum(), b.sum()) < 0.8 * N:
        return support
    stats = {}
    y = np.where(b, z, np.nan)
    for k in models:
        weights = np.ones(1) if k == "hold" else fit(u[k], x, a)
        pred = np.where(b, v[k] @ weights, np.nan)
        result = measure(pred, y)
        stats[k] = {
            j: result[j] for j in ("rmse", "miss", "false", "observed", "timing_min")
        }
        stats[k]["strict"] = close_events(pred, y)
    for row in stats.values():
        row["pass"] = all(
            row["rmse"] < stats[c]["rmse"]
            and row["miss"] <= stats[c]["miss"]
            and row["false"] <= stats[c]["false"]
            for c in baseline
        )
        row["strict_pass"] = row["pass"] and all(
            row["strict"][j] <= stats[c]["strict"][j]
            for c in baseline
            for j in ("miss", "false")
        )
    return support | {"scores": stats}


def pulse(raw, lag, offset, clean):
    q = {}
    for site, x in raw.items():
        s = np.where(x[:, 1] == 0, x[:, 0], np.nan) if clean else x[:, 0]
        q[site] = shifted(s, offset) if site in NEW else s
    base = np.column_stack((np.ones(N), shifted(q["old"], -lag)))
    a, b = q["odm"], q["byron"]
    features = {
        "lag": base,
        "inlet": np.c_[base, a],
        "north": np.c_[base, b],
        "both": np.c_[base, a, b],
        "surge": np.c_[base, a, b, a - shifted(a, -4), b - shifted(b, -4)],
    }
    return features, q["grant"]


def spikes(blocks):
    train, test = blocks
    result = {}
    target = test["grant"][:, 0]
    idx, g = turns(target)
    short = (np.diff(idx) <= 4) & (np.diff(g[idx]) == 0)
    brief = np.zeros(N, dtype=bool)
    for i in np.flatnonzero(short):
        brief[idx[i] : idx[i + 1]] = True

    def diff(a):
        return a - shifted(a, -1)

    for k in ("odm", "byron", "old"):
        a, b = diff(train[k][:, 0]), diff(test[k][:, 0])
        x = diff(target)
        ok = np.isfinite(b + x)
        if not np.isfinite(a).any() or ok.sum() < 2:
            continue
        cut = np.nanquantile(abs(a), 0.9)
        event = abs(b) > cut
        result[k] = {
            "r": np.corrcoef(x[ok], b[ok])[0, 1],
            "threshold": cut,
            "brief": (ok & brief).sum(),
            "brief_hits": (ok & brief & event).sum(),
            "other": (ok & ~brief).sum(),
            "other_hits": (ok & ~brief & event).sum(),
        }
    return result


def lead(raw, steps):
    def series(name):
        x = shifted(raw[name][:, 0], -steps)
        assert np.isnan(x[:steps]).all()
        np.testing.assert_array_equal(x[steps:], raw[name][:-steps, 0])
        return np.column_stack([x] + [x - shifted(x, -k) for k in (1, 4, 12)])

    grant = series("grant")
    local = np.column_stack([np.ones(N), grant])
    group = np.column_stack([local, series("old"), series("odm"), series("byron")])
    t = raw["time"]
    phase = np.outer(t, 2 * np.pi / np.array([12.4206012, 12.0, 23.93447, 25.81934]))
    out = {
        "hold": grant[:, :1],
        "local": local,
        "near": group,
        "harmonic": np.column_stack([group, np.cos(phase), np.sin(phase)]),
    }
    return out, raw["grant"][:, 0]


def extra_inputs():
    h = receipt()
    h["files"]["intake.py"] = digest(HERE / "intake.py")
    h["files"]["responses.json"] = digest(HERE / "responses.json")
    h["plans"].update(PLANS)
    for k, v in PLANS.items():
        if (HERE / k).exists():
            assert digest(HERE / k) == v
    return h


def analysis():
    settings = json.loads((HERE / "responses.json").read_text())
    out, future = {}, {}
    for y, months in WINDOWS.items():
        raw = readings(y)
        for m in months:
            if m in (6, 8):
                continue
            tag = f"{y}-{m:02d}"
            original = settings[tag]["old-+0"]
            if "settings" not in original:
                continue
            delay = original["settings"][-1]
            q = grid(raw, y, m)
            blocks = last_two_weeks(q)
            out[tag] = {"spikes": spikes(blocks)}
            for name, step, clean in (
                ("main", 0, False),
                ("clean", 0, True),
                ("advance", 1, False),
                ("delay", -1, False),
            ):
                cases = [pulse(b, delay, step, clean) for b in blocks]
                out[tag][name] = score(cases, list(cases[0][0]), ["lag"])
            q["time"] = 0.25 * np.arange(len(q["grant"]))
            blocks = last_two_weeks(q)
            future[tag] = {}
            for horizon in (1, 4):
                for embargo in (1, 0, 4):
                    # Same model for equal total delays. No later meter enters.
                    gap = horizon + embargo
                    runs = [lead(b, gap) for b in blocks]
                    label = f"{15 * horizon}min-{15 * embargo}min"
                    future[tag][label] = score(
                        runs, list(runs[0][0]), ["hold", "local"]
                    )
            assert future[tag]["15min-60min"] == future[tag]["60min-15min"]
    save("intake", out)
    save("notice", future)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["lock", "evaluate", "verify"])
    opt = p.parse_args().action
    with patch.dict(SITES, NEW):
        if opt == "lock":
            assert (
                not (HERE / "intake.json").exists()
                and not (HERE / "notice.json").exists()
            )
            save("extra", extra_inputs())
            return
        assert extra_inputs() == json.loads((HERE / "extra.json").read_text())
        analysis()
        items = {k: digest(HERE / (k + ".json")) for k in ("extra", "intake", "notice")}
        if opt == "verify":
            assert items == json.loads((HERE / "intake-seal.json").read_text())
        else:
            save("intake-seal", items)


if __name__ == "__main__":
    main()
