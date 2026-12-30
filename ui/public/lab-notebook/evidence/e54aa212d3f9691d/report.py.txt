"""Temperature response, passive response and matched scores."""

import json
import sys
from pathlib import Path

import events
import numpy as np
from daylight_scores import CONTROLS
from memory import digest
from projection import evaluate
from pulse import KEYS, SITES
from validate import load

HERE = Path(__file__).resolve().parent
CHANGED = ("river", "trend", "weather")
MODES = (*CHANGED, "direct", "solver")
CONTROL = (*CONTROLS, "pair")


def response(x):
    i = int(np.argmax(x))
    hit = np.where(x > 0.01)[0]
    result = {"peak": float(x[i]), "first": None, "peak_hour": None, "mid": None}
    if hit.size:
        cum = np.cumsum(np.maximum(x, 0.0))
        result.update(
            first=(int(hit[0]) + 1) / 4,
            peak_hour=(i + 1) / 4,
            mid=(1 + int(np.searchsorted(cum, cum[-1] / 2))) / 4,
        )
    return result


def kernel(signal, deltas):
    effect = np.zeros_like(signal)
    for i, z in enumerate(deltas):
        k = i * 96
        if k >= len(signal):
            break
        effect[k:] += z * signal[: len(signal) - k]
    return effect


def check(path, t):
    with np.load(path) as f:
        np.testing.assert_array_equal(f["times"], t)
        np.testing.assert_array_equal(f["sites"], SITES)
        return f["future"].astype(float)


def day_result(x, out, d, forecast):
    raw = out / "tracer" / (d + ".npz")
    meta = load(raw.with_suffix(".json"))
    store = x / "heatrenewal" / (d + "-C.npz")
    old = load(HERE.parent / "delta_heat_renewal_20261230" / "results.json")["issues"][d]["meta"]
    assert digest(store) == old["runs"]["C"]["array"]
    with np.load(raw) as f:
        t = f["times"]
        p = f["tracer"]
        np.testing.assert_array_equal(f["sites"], SITES)
    issue = meta["issue"]
    assert np.all(t == issue + np.arange(1, len(t) + 1) * 900)
    hashes = {"tracer": digest(raw), "base": digest(store)}
    control = check(store, t)
    runs = {}
    for mode in ("warm", "cold"):
        path = out / mode / store.name
        runs[mode] = check(path, t)
        with np.load(path) as a, np.load(store) as b:
            np.testing.assert_array_equal(a["warm"], b["warm"])
        hashes[mode] = digest(path)
        meta[mode] = load(path.with_suffix(".json"))["budget"]
    signal = (runs["warm"] - runs["cold"]) * 0.5
    midpoint = (runs["warm"] + runs["cold"]) * 0.5 - control
    n = int(meta["supported_h"] * 4)
    report = {}
    for i, s in enumerate(SITES):
        heat = response(signal[:n, i])
        dye = response(p[:n, i])
        nonlinearity = float(np.max(abs(midpoint[:n, i])))
        eligible = bool(heat["first"] and nonlinearity < 0.05)
        r = {"heat": heat, "dye": dye, "midpoint": nonlinearity, "eligible": eligible}
        if heat["first"] and dye["first"]:
            r.update(ratio=heat["peak"] / dye["peak"], delay=heat["mid"] - dye["mid"])
        report[s] = r
    pulse = {"meta": meta, "hashes": hashes, "response": report}
    if not forecast:
        return pulse
    source = load(out / (d + "-input.json"))
    path = out / store.name
    direct = check(path, t) - control
    rec = {
        "issue": issue,
        "water": meta["water"],
        "supported_h": meta["supported_h"],
        "full_h": meta["full_h"],
        "source": source,
        "solver": digest(path),
        "budget": load(path.with_suffix(".json"))["budget"],
        "discrepancy": {},
    }
    with np.load(x / "heatevents" / "combined" / (d + ".npz")) as f:
        fields = {k: f[k] for k in (*CONTROL, "times", "sites")}
    np.testing.assert_array_equal(fields["times"], t)
    np.testing.assert_array_equal(fields["base"], control)
    effect = {m: kernel(signal, source["delta"][m]) for m in CHANGED}
    for i, s in enumerate(SITES):
        rms = float(np.mean((effect["river"][:n, i] - direct[:n, i]) ** 2) ** 0.5)
        rec["discrepancy"][s] = {"rms": rms, "eligible": report[s]["eligible"] and rms < 0.05}
    effect["direct"] = direct
    handoff = np.minimum((t - issue) / 90000, 1.0)
    for k, a in effect.items():
        fields[k] = fields["pair"] + a * handoff[:, None]
    fields["solver"] = control + direct
    folder = out / "point"
    np.savez(folder / (d + ".npz"), **fields)
    (folder / (d + ".json")).write_text(json.dumps(rec, allow_nan=False) + "\n")
    return pulse


def run(task, root, db, out):
    (out / "point").mkdir(exist_ok=True)
    forecast = task == "forecast"
    result = {d: day_result(root, out, d, forecast) for d in KEYS}
    path = out / "pulses.json"
    if not forecast:
        path.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
        for d, v in result.items():
            print(d, v["response"]["RVB"])
        return
    assert load(path) == result
    previous = load(HERE.parent / "delta_heat_events_20261230" / "combined.json")
    evaluate(
        out / "point",
        db,
        out,
        "forecast",
        previous,
        CONTROL,
        MODES,
        ("average", "coherence", "residual", "pair"),
    )
    events.run(
        root,
        db,
        out,
        study="forecast",
        name="events",
        folder="point",
        modes=("fallback", "base", "hold", "residual", "pair", *MODES),
    )


if __name__ == "__main__":
    run(sys.argv[1], *map(Path, sys.argv[2:]))
