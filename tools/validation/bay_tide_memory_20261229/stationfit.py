"""Freeze station estimates and their eligibility from the history on one launch clock."""

from pathlib import Path

import numpy as np
from catalog import LATER, ROOT, SRC, TRACE, content, read, save
from clockfit import W, ceiling, stand, summary
from freeze import guard
from horizon import enabled, long

from collect import C37, WORK

CUTS = {
    "full": 0,
    "omit": 1,
    "six": 24,
    "day": 96,
    "low": 0,
    "high": 0,
    "last": 0,
    "utc7": 0,
    "vintage": 0,
}
FIELDS = [
    "hold",
    "mean",
    "basic",
    "direct",
    "compound",
    "wide",
    "fade",
    "quick",
    "cut",
    "reverse",
    "half",
    "slow",
    "span",
    "retained",
    "turn",
    "other",
    "test2",
    "test3",
    "phase",
    "median",
    "misplaced",
    "local",
    "level",
    "persistent",
]


def factors(t, x, ft, rich):
    """Backward and forward controls on the same clock. No labels are arguments."""
    v = x[-W:]
    prior = x[-2 * W : -W]
    meta, pre = summary(v), summary(prior)
    details = {
        "hours": meta["hours"],
        "last": meta["last"],
        "n": meta["n"],
        "closing": meta["closing"],
        "previous": pre["hours"],
        "strict": False,
        "relaxed": False,
    }
    if not meta["accepted"]:
        return {}, details
    h = (ft - t[-1]) / 3600.0
    fresh = stand(t[-W:], v, ft)
    results = {
        "hold": fresh["hold"],
        "mean": fresh["mean"],
        "basic": ceiling(fresh["basic"]),
        "direct": ceiling(fresh["product"]),
    }
    strict = bool(enabled(v) and np.isfinite(v[-12:]).any())
    relaxed = bool(meta["hourly"] and meta["closing"] >= 20)
    details.update(
        dense=strict,
        hourly=relaxed,
        scale=max(5.0, 0.03 * float(np.nanmean(v)), float(np.nanstd(v))),
    )
    if not pre["accepted"] or not (strict or relaxed):
        return results, details
    details.update(
        strict=strict,
        relaxed=relaxed,
        long21=bool(enabled(x[-2016:])),
        long28=bool(enabled(x[-2688:])),
    )
    # Keep the original 25h phase convention exactly for the registered control.
    tide = stand(t[-2 * W : -W], prior, ft)
    first = ceiling(tide["basic"])
    ref = stand(ft, first, ft)
    extra = 0.5 * (fresh["productWave"] - ref["productWave"])
    z = v[-100:]
    offset = np.nanmean(z - first[:100])
    w = np.exp(-h / 120)

    def short(amount, change=extra, duration=w):
        return ceiling(np.maximum(0.0, first + amount * duration) + change)

    wide = long(x[-2688:], h)
    compound = short(offset)

    def blend(a, wt=w):
        return wide + (a - wide) * wt

    fade = blend(compound)
    assert np.all(
        (fade >= np.minimum(compound, wide) - 1e-7)
        & (fade <= np.maximum(compound, wide) + 1e-7)
    )
    results.update(wide=wide, compound=compound, fade=fade)
    if not rich:
        return results, details
    # Tide-aligned residual and intentionally displaced control.
    aligned = stand(t[-2 * W : -W], prior, t[-100:])
    diff = z - ceiling(aligned["basic"])
    match = np.nanmean(diff)
    wrong = np.nanmean(z - first[100:200])
    results.update(
        quick=blend(compound, np.exp(-h / 24)),
        cut=blend(compound, h <= 120),
        reverse=blend(compound, 1 - w),
        half=blend(compound, 0.5),
        slow=blend(compound, np.exp(-np.maximum(h - 120.0, 0.0) / 120)),
        phase=blend(short(match)),
        median=blend(short(np.nanmedian(diff))),
        misplaced=blend(short(wrong)),
        local=blend(results["direct"]),
        level=blend(short(match, change=0.0)),
        persistent=blend(short(match, duration=1.0)),
    )
    # Movement relative to the closing span and the two previous blocks of 25 hours.
    floor = max(5.0, 0.03 * float(np.nanmean(z)))
    span = max(floor, float(np.nanmax(z) - np.nanmin(z)))
    shifted = abs(float(offset)) > span
    a, b = v[-300:-200], v[-200:-100]
    supported = min(np.isfinite(q).sum() for q in (a, b)) >= 20
    turned = bool(
        supported
        and (np.nanmean(z) - np.nanmean(b)) * (np.nanmean(b) - np.nanmean(a)) < 0
    )
    details.update(
        offset=float(offset),
        matched=float(match),
        span=span,
        suppress=shifted,
        supported=bool(supported),
        turned=turned,
    )
    results.update(
        span=wide if shifted else fade,
        retained=blend(short(offset, duration=1.0)),
        turn=wide if turned else fade,
        other=compound if turned else fade,
    )
    # Forecast each prior week's data from its earlier record. Keep an equal
    # number of calendar slots even when the 28-day estimate is unavailable.
    errors = []
    for end in (W, 2 * W):
        y = x[-end:][:W]
        if np.isfinite(y).sum() < 0.8 * W:
            break
        past = np.pad(x[:-end], (end, 0), constant_values=np.nan)
        before = t - end * 900
        clocks = before[-1] + 900 * np.arange(1, 1345)
        assert np.array_equal(clocks[:W], t[-end:][:W]) and clocks[W - 1] <= t[-1]
        old, p = factors(before, past, clocks, False)
        if not (p["strict"] if strict else p["relaxed"]):
            break
        errors.append(
            [
                float(np.nanmean((old[k][:W] - y) ** 2))
                for k in ("compound", "wide", "hold")
            ]
        )
    details["tests"] = len(errors)
    for n in (2, 3):
        name = "test" + str(n)
        results[name] = fade
        if len(errors) == 2:
            weight = 1 / np.maximum(np.mean(errors, axis=0)[:n], floor**2)
            weight = weight / weight.sum()
            details[name] = weight.tolist()
            results[name] = sum(
                part * results[k]
                for part, k in zip(weight, ("compound", "wide", "hold"))
            )
    return results, details


def predict(c, rd, history, cut):
    n = rd["n"]
    delay = CUTS[cut]
    off = -3600 if cut == "utc7" else 0
    end = len(history["t"]) - delay
    t = history["t"][:end] + off
    hist = history["first" if cut == "vintage" else "y"][:end].astype(float)
    if cut == "low":
        hist *= 0.97
    if cut == "high":
        hist *= 1.03
    times = rd["issue"] + 900 * np.arange(1, n + 1) + off
    assert times[0] - t[-1] == 900 * (delay + 1) and len(hist) >= 2688
    out = {k: np.full((n, len(SRC)), np.nan) for k in FIELDS}
    out["t"] = times - off
    meta = []
    for j, x in enumerate(hist.T):
        if cut == "last":
            where = np.flatnonzero(np.isfinite(x))
            if len(where):
                x[where[-1]] *= 1.30
        p, d = factors(t, x, times, True)
        for k, v in p.items():
            assert len(v) == n and np.isfinite(v).all()
            out[k][:, j] = v
        meta.append(d)
    np.savez(TRACE / (c + "-" + cut + ".npz"), **out)
    return {
        "hash": content(out),
        "cutoff": int(t[-1]),
        "shift": off,
        "sites": meta
        if cut == "full"
        else [
            [i for i, d in enumerate(meta) if d[key]] for key in ("strict", "relaxed")
        ],
    }


def main():
    cases = read("archive.json")["cases"]
    allow = guard()
    seals = {}
    for c, s in cases.items():
        allow.clear()
        file = WORK / (c + "-train.npz")
        allow.add(file)
        for path in (
            LATER / (c + "-match.npz"),
            C37 / "transfer.json",
            ROOT / "input" / "research-archive-b.tgz",
        ):
            try:
                with path.open("rb"):
                    pass
            except PermissionError as e:
                assert str(e) == "blocked input"
            else:
                raise ValueError("Access")
        history = dict(np.load(file))
        assert content(history) == s["train"] and history["t"][-1] == s["issue"]
        seals[c] = {
            k: predict(c, s, history, k)
            for k in CUTS
            if k != "vintage" or s["group"] == "recent"
        }
        print(c, sum(d["strict"] for d in seals[c]["full"]["sites"]), flush=True)
    allow.clear()
    allow.add(Path("fitted.json").resolve())
    save("fitted", {"cases": seals, "denied": 3 * len(cases)})


if __name__ == "__main__":
    main()
