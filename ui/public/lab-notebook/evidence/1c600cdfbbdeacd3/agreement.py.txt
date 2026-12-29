"""Separate clock-only safeguard and conditional hydraulic supply. No future measurements."""

import sys
from pathlib import Path

import numpy as np
from catalog import EARLY, LATER, SRC, TRACE, content, read, save
from clockfit import W, stand
from freeze import guard
from partition import fading

from collect import C37, CAL, RECENT, WORK


def coherence(a, b, floor):
    x = a[:480] - a[:480].mean()
    y = b[:480] - b[:480].mean()
    den = float(np.mean(x * x + y * y))
    return float(np.clip(2 * np.mean(x * y) / max(1e-9, den, 2 * floor**2), 0.0, 1.0))


def week(t, x, clock, meta, p):
    v = x[-W:]
    u = x[-2 * W : -W]
    use = meta["strict"] or meta["relaxed"]
    direct = p["direct"]
    if not use:
        return {}, {}
    old = stand(t[-2 * W : -W], u, clock)["productWave"]
    recent = stand(t[-W:], v, clock)["productWave"]
    floor = max(5.0, 0.03 * float(np.nanmean(v)))
    agreement = coherence(recent, old, floor)
    raw = coherence(recent, old, 0.0)
    wide = p["wide"]
    fade = p["fade"]
    keep = p["retained"]
    scale = max(float(np.std(recent[:480])), floor)
    diff = abs(float(wide[:100].mean() - np.nanmean(v[-100:])))
    memory = 1 / (1 + (diff / scale) ** 2)
    values = {
        "agree": wide + (fade - wide) * agreement,
        "unscaled": wide + (fade - wide) * raw,
        "reverse": wide + (fade - wide) * (1 - agreement),
        "shift": keep + (fade - keep) * memory,
        "steady": keep,
        "balanced": 0.5 * (fade + keep),
        "median": np.median(np.stack([wide, fade, direct]), axis=0),
    }
    stats = {"agreement": agreement, "raw": raw, "memory": memory}
    return values, stats


def meter(history, sites, source):
    clock = source["t"]
    t = history["t"]
    assert t[-1] + 900 == clock[0]
    out = {}
    details = []
    for j, m in enumerate(sites):
        vals = {}
        status = {}
        if m.get("dense") or m.get("hourly"):
            p = {
                k: source[k][:, j]
                for k in ("wide", "direct", "fade", "retained", "hold", "basic")
            }
            vals, status = week(t, history["y"][:, j], clock, m, p)
            for tag in ("dense", "hourly"):
                if not m[tag]:
                    continue
                enabled = m["strict"] if tag == "dense" else m["relaxed"]
                q = p["fade"] if enabled else p["direct"]
                vals[tag] = q
                for k, z in (
                    ("simple", p["basic"]),
                    ("still", p["hold"]),
                    ("half", 0.5 * (p["hold"] + p["direct"])),
                ):
                    vals[tag + "_" + k] = q if enabled else z
        details.append(status)
        for k, z in vals.items():
            assert np.isfinite(z).all()
            if k not in out:
                out[k] = np.full((len(clock), len(SRC)), np.nan)
            out[k][:, j] = z
    return out, details


def average(x):
    # Full forward/back windows are allowed only inside model trajectories.
    cs = np.cumsum(np.vstack([np.zeros(x.shape[1]), x]), axis=0)
    idx = np.clip(np.arange(len(x)) - 49, 0, len(x) - 100)
    return (cs[idx + 100] - cs[idx]) / 100


def supply(c, source, r):
    train = dict(np.load(EARLY / (c + "-train.npz")))
    field = dict(np.load(EARLY / (c + "-field.npz")))
    assert content(train) == r["original"] and content(field) == r["baseline"]
    base = field["base"]
    h = np.arange(1, len(base) + 1)[:, None] / 4
    shift, valid = fading(train["y"], base)
    hydro = np.maximum(0.0, base + np.exp(-h / 120) * shift)
    slow, corrected = average(base), average(hydro)
    out = {"hydro": hydro}
    clips = {}
    for tag in ("dense", "hourly"):
        gauge = source[tag]
        low = average(gauge)
        trend = slow - slow[:1]
        tested = {
            "feed": gauge + trend,
            "partial": gauge + 0.5 * trend,
            "reverse": gauge - trend,
            "level": gauge + corrected - low,
            "tide": hydro + low - corrected,
            "mean": 0.5 * (gauge + hydro),
            "median": np.median(np.stack([gauge, hydro, base]), axis=0),
        }
        for key, z in tested.items():
            text = tag + "_" + key
            clips[text] = (z < 0).sum(0).tolist()
            out[text] = np.maximum(z, 0.0)
    return out, {"active": valid.tolist(), "clips": clips}


def main(mode):
    assert mode in ("agreement", "conditional")
    meta = read("archive.json")["cases"]
    fitted = read("fitted.json")["cases"]
    conditional = mode == "conditional"
    earlier = read("agreement.json")["cases"] if conditional else None
    permit = guard()
    results = {}
    for c in RECENT if conditional else CAL + RECENT:
        r = meta[c]
        permit.clear()
        blocked = [
            LATER / (c + "-match.npz"),
            C37 / "transfer.json",
            Path("paired.json"),
        ]
        if conditional:
            permit.update([EARLY / (c + "-train.npz"), EARLY / (c + "-field.npz")])
        else:
            permit.add(WORK / (c + "-train.npz"))
            blocked.append(EARLY / (c + "-field.npz"))
        for test in blocked:
            try:
                with test.open("rb"):
                    pass
            except PermissionError as e:
                assert str(e) == "blocked input"
            else:
                raise ValueError("unsealed")
        if conditional:
            source = dict(np.load(TRACE / (c + "-agreement.npz")))
            assert content(source) == earlier[c]["hash"]
            pred, stats = supply(c, source, r)
        else:
            source = dict(np.load(TRACE / (c + "-full.npz")))
            assert content(source) == fitted[c]["full"]["hash"]
            train = dict(np.load(WORK / (c + "-train.npz")))
            assert content(train) == r["train"]
            pred, stats = meter(train, fitted[c]["full"]["sites"], source)
        pred["t"] = source["t"]
        assert np.array_equal(pred["t"], r["issue"] + 900 * np.arange(1, r["n"] + 1))
        np.savez(TRACE / (c + "-" + mode + ".npz"), **pred)
        results[c] = {"hash": content(pred), "stats": stats, "denied": len(blocked)}
    permit.clear()
    permit.add(Path(mode + ".json").resolve())
    save(mode, {"cases": results})


if __name__ == "__main__":
    main(sys.argv[1])
