"""Matched single-pipe observations and unsmoothed Saint-Venant gate responses.

All reported discharges use the source unit ft³/s so a marker radius has a
direct physical interpretation. The compiled solver takes SI inputs.
"""

import sys
from pathlib import Path

import fdmr_py
import numpy as np

from alviso_documents import sha
from read_gate_plot import PAIR, STORE, calibrated, lock, read, write

FT = 0.3048
AREA = 4 * np.pi
G = 9.81 / FT
C = 0.65
COEFF = np.geomspace(0.01, 10.0, 121)
BANDS = {
    "all": lambda x: x > 0.0,
    "low": lambda x: x < 0.63,
    "high": lambda x: x >= 0.63,
}
GAPS = (0, 1, 3, 6)
NAMES = ("calibrated", "hinge", "drag", "both")
GROUPS = {"main": (0.25, 0.0), "wide": (0.5, 0.0), "shift": (0.25, 0.125)}
FILE = STORE / "discharge-residuals.npz"


def compiled(head, gap, coefficient):
    # Elevations relative to the pipe invert. Reverse flow disabled.
    assert gap in GAPS
    depth = 4.0 - gap / 12.0
    radius = 2.0
    device = (1, radius * FT, 0.0, 0.0, 1.0, coefficient, coefficient, 1.0, 0.0)
    out = (
        np.array(
            [
                fdmr_py.gate_device_flow(device, depth * FT, (depth - h) * FT)
                for h in head
            ]
        )
        / FT**3
    )
    # Independent area from a circular segment cut off at the crown.
    a = gap / 12.0
    missing = radius**2 * np.arccos((radius - a) / radius) - (radius - a) * np.sqrt(
        2 * radius * a - a * a
    )
    direct = coefficient * (AREA - missing) * np.sqrt(2 * G * np.clip(head, 0.0, depth))
    np.testing.assert_allclose(direct, out, rtol=1.0e-12, atol=1.0e-12)
    return out


def tests():
    probe = np.array(
        [-2.0, -0.5, 0.0, 0.125, 0.22, 0.65, 1.0, 2.7, 3.5, 3.99, 4.0, 6.0]
    )
    for gap in GAPS:
        y = compiled(probe, gap, C)
        assert np.all(y[:3] == 0.0) and min(np.diff(y)) >= 0.0 and y[-1] == y[-2]
    full = compiled(probe, 0, 1.0)
    np.testing.assert_allclose(compiled(probe, 0, C), full * C)
    # Independent held-level solve on one pipe, two levels and a gate.
    up = 1.2192
    down = 0.9144
    dev = (1, 0.6096, 0.0, 0.0, 1.0, C, C, 1.0, 0.0)
    held = [(0, [up, up]), (1, [down, down])]
    sv = fdmr_py.SaintVenant(
        2,
        [],
        [],
        [],
        [],
        ([up, down], [], [[0.0, 0.0]]),
        300.0,
        2,
        0.6,
        1.0e-8,
        held,
        [],
        [],
        [(0, 1, [dev], 0)],
    )
    sv.step([], [])
    flow = sv.elements()[0]
    expect = fdmr_py.gate_device_flow(dev, up, down)
    assert abs(flow / expect - 1.0) < 1.0e-6
    return {
        "bound_points": len(probe),
        "gap_inches": GAPS,
        "compiled_sha256": sha(Path(fdmr_py.__file__)),
        "network_flow_m3_s": flow,
        "device_flow_m3_s": expect,
        "positive_head_m": up - down,
        "relative_difference": abs(flow / expect - 1.0),
    }


def data():
    info = read("markers")
    assert info["lock"] == lock("read") and info["sha256"] == sha(PAIR)
    with np.load(PAIR, allow_pickle=False) as v:
        head = v["head"]
        q = v["observed"]
        p = v["calculated"]
        sigma = v["uncertainty"]
    assert (
        np.all(np.diff(head) >= 0.0)
        and np.all(head > sigma[0])
        and np.all(q > sigma[1])
    )
    assert max(abs(calibrated(head) - p)) < 0.25
    return head, q, p, sigma


def basis(head):
    unit = compiled(head, 0, 1.0)
    x = head[:, None]
    hinge = x / np.hypot(x, COEFF)
    drag = 1.0 / np.sqrt(1.0 + x / COEFF)
    curves = np.column_stack(
        (
            np.ones(len(head)),
            hinge,
            drag,
            (hinge[:, :, None] * drag[:, None, :]).reshape(len(head), -1),
        )
    )
    width = len(COEFF)
    i = 1 + width
    j = i + width
    return unit[:, None] * curves, {
        "calibrated": slice(0, 1),
        "hinge": slice(1, i),
        "drag": slice(i, j),
        "both": slice(j, None),
    }


def choose(rows, y, kind):
    # Analytic positive least-squares amplitude conditional on each shape.
    xx = np.einsum("ij,ij->j", rows, rows)
    xy = y @ rows
    amp = np.clip(xy / xx, 0.0, 1.0)
    loss = (amp * xx - 2.0 * xy) * amp
    k = int(np.argmin(loss))
    flat = (
        (int(k // len(COEFF)), int(k % len(COEFF)))
        if kind == "both"
        else (() if kind == "calibrated" else (k,))
    )
    note = {
        "coefficient": float(amp[k]),
        "shape_ft": [float(COEFF[i]) for i in flat],
        "at_limit": bool(
            amp[k] >= 1.0 - 1.0e-12
            or amp[k] <= 1.0e-12
            or any(i in (0, len(COEFF) - 1) for i in flat)
        ),
    }
    return k, amp[k], note


def groups(values, width, anchor):
    return np.floor((values - anchor) / width).astype(int)


def cross(head, q, bins):
    curves, columns = basis(head)
    forecasts = {name: np.full_like(head, np.nan) for name in NAMES}
    folds = []
    for j in np.unique(bins):
        test = bins == j
        train = ~test
        assert not (set(head[train]) & set(head[test]))
        nblocks = len(np.unique(bins[train]))
        record = {
            "bin": int(j),
            "test": int(test.sum()),
            "train": int(train.sum()),
            "other_blocks": nblocks,
            "fits": {},
        }
        if nblocks >= 4 and train.sum() >= 10:
            for name, where in columns.items():
                feature = curves[:, where]
                k, amp, note = choose(feature[train], q[train], name)
                forecasts[name][test] = feature[test, k] * amp
                record["fits"][name] = note
        folds.append(record)
    return forecasts, folds


def one(x):
    if len(x) < 3:
        return {"n": len(x)}
    return {
        "n": len(x),
        "rmse": float(np.sqrt(x @ x / len(x))),
        "bias": float(x.mean()),
        "mae": float(abs(x).mean()),
        "medae": float(np.median(abs(x))),
        "max_abs": float(max(abs(x))),
    }


def score(idx, obs, methods, cmask=None):
    valid = np.isfinite(obs)
    for y in methods.values():
        valid &= np.isfinite(y)
    if cmask is not None:
        valid &= cmask
    return {
        k: {name: one((yp - obs)[valid & f(idx)]) for name, yp in methods.items()}
        for k, f in BANDS.items()
    }


def models(head, q, baseline, layout):
    estimates, folds = cross(head, q, groups(baseline, *layout))
    fixed = {"pipe" + str(m): compiled(head, m, C) for m in GAPS}
    main = {**fixed, "agency_law": calibrated(head), **estimates}
    return main, folds


def contrast(values, name, ref):
    result = {}
    for band, m in values.items():
        if "rmse" not in m[name] or m[ref]["rmse"] == 0.0:
            return None
        result[band] = m[name]["rmse"] / m[ref]["rmse"] - 1.0
    return result


def compare(key, candidate, ref, checks):
    base = contrast(checks["main"]["matched"], candidate, ref)
    stability = {}
    for lab, track in checks.items():
        z = contrast(track["matched"], candidate, ref)
        if z is not None and lab != "main":
            stability[lab] = z
    checks_complete = bool(base and len(stability) == 2)
    if not base:
        return {"supported": False}
    shape = any(
        fold["fits"].get(candidate, {}).get("at_limit", False)
        for track in checks.values()
        for fold in track["folds"]
    )
    target = {"high": -0.05, "all": -0.05, "low": 0.0 if key == "pipe" else -0.05}
    kept = all(base[b] <= target[b] for b in base)
    stable = all(max(c.values()) <= 0.0 for c in stability.values())
    return {
        "supported": True,
        "at_search_bound": shape,
        "base": base,
        "sensitivity": stability,
        "passes_criterion": bool(kept),
        "all_groups": checks_complete,
        "stable": bool(stable),
    }


def replay(head, q, agency):
    out = {}
    for lab, spec in GROUPS.items():
        table, folds = models(head, q, head, spec)
        table["agency_symbols"] = agency
        matched = score(head, q, table)
        out[lab] = {
            "matched": matched,
            "folds": folds,
            "width_ft": spec[0],
            "anchor_ft": spec[1],
            "per_block": [
                {
                    "bin": int(b),
                    "metrics": score(head, q, table, groups(head, *spec) == b)["all"],
                }
                for b in np.unique(groups(head, *spec))
            ],
        }
        if lab == "main":
            # Keep the individual paired residuals outside Git.
            np.savez_compressed(
                FILE, **{name: v - q for name, v in table.items()}, head=head
            )
    return out


def perturb(head, q, sigma):
    # Keep primary group membership and head regimes frozen during a perturbation.
    # All shifts affect both training and testing inputs. Each deletion refits.
    def result(x, y, known):
        table, _ = models(x, y, known, GROUPS["main"])
        return score(known, y, table)

    offsets = {}
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx or dy:
                offsets[f"{dx},{dy}"] = result(
                    head + dx * sigma[0], q + dy * sigma[1], head
                )
    omit = {}
    for i in range(len(head)):
        keep = np.arange(len(head)) != i
        omit[str(i)] = result(head[keep], q[keep], head[keep])
    return offsets, omit


def summarize(candidate, reference, runs):
    effects = [contrast(m, candidate, reference) for m in runs.values()]
    ok = [r for r in effects if r is not None]
    spread = (
        {b: [min(v[b] for v in ok), max(v[b] for v in ok)] for b in BANDS} if ok else {}
    )
    return {
        "complete": len(ok) == len(runs),
        "passing": len(ok) == len(runs) and max(max(r.values()) for r in ok) < 0.0,
        "change": spread,
    }


def main():
    token = lock("discharge")
    assert not FILE.exists() and not Path("pipe.json").exists()
    tests_result = tests()
    head, q, p, sigma = data()
    tracks = replay(head, q, p)
    shifts, deletes = perturb(head, q, sigma)
    outcomes = {}
    for proposal in ("pipe1", "pipe3", "pipe6", *NAMES):
        ref = "calibrated" if proposal in NAMES[1:] else "pipe0"
        verdict = compare(
            "hinge" if ref == "calibrated" else "pipe", proposal, ref, tracks
        )
        safe = summarize(proposal, ref, shifts)
        singly = summarize(proposal, ref, deletes)
        verdict.update(reference=ref, marker=safe, omissions=singly)
        verdict["advance"] = bool(
            verdict["supported"]
            and verdict["passes_criterion"]
            and verdict["stable"]
            and not verdict["at_search_bound"]
            and safe["passing"]
            and singly["passing"]
        )
        outcomes[proposal] = verdict
    report = {
        "lock": token,
        "tests": tests_result,
        "pairs_sha": sha(PAIR),
        "differences_sha": sha(FILE),
        "tracks": tracks,
        "decision": outcomes,
        "shifts": shifts,
        "omissions": deletes,
        "units": "cfs per pipe, index in ft, bias is simulated minus observed",
    }
    write("pipe", report)
    print(
        {
            k: round(v.get("rmse", float("nan")), 3)
            for k, v in tracks["main"]["matched"]["all"].items()
        }
    )
    for k, g in outcomes.items():
        print(k, g.get("base"), g.get("at_search_bound"), g["advance"])


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        print(tests())
    else:
        main()
