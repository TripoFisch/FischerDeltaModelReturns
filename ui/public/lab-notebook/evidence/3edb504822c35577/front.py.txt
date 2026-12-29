"""Use measured prelaunch tendencies to move the edge of a salt front."""

import os
import sys
from pathlib import Path

import numpy as np
from paths import topology

from catalog import EARLY, LATER, ROOT, SRC, ST, TRACE, content, read, save
from clockfit import W, ceiling, least, summary, waves
from freeze import SCENARIOS

MODES = ("full", "strict", "six", "day", "low", "high", "last", "utc7")


def guard():
    allow = set()

    def audit(event, args):
        if event != "open" or not isinstance(args[0], (bytes, str)):
            return
        p = Path(os.fsdecode(args[0])).resolve()
        if p in allow or not p.is_relative_to(ROOT):
            return
        if p == Path("front.json").resolve() and str(args[1]).startswith("w"):
            return
        raise PermissionError("outside forecast boundary")

    sys.addaudithook(audit)
    return allow


def earlier(c, r, allow):
    path = EARLY / f"{c}.npz"
    allow.clear()
    allow.add(path)
    forbidden = [
        LATER / f"{c}.npz",
        ROOT / "input/research-archive-b.tgz",
        ST / "files" / (r["archive"] + "-1.json"),
        Path("review.json"),
    ]
    for f in forbidden:
        try:
            with f.open("rb"):
                pass
        except PermissionError as ex:
            assert str(ex) == "outside forecast boundary"
        else:
            raise AssertionError("guard")
    with np.load(path) as z:
        before = dict(z)
    assert content(before) == r["train"]
    for k in MODES:
        allow.add(TRACE / f"{c}-{k}.npz")
        allow.add(TRACE / f"front-{c}-{k}.npz")
    return before


def gradient(t, x, target):
    a, b = waves(t), waves(target)
    design = np.column_stack([np.ones(len(t)), (t - t[-1]) / 90000.0, a.real, a.imag])
    coeff = least(design, x)
    tide = np.column_stack([b.real, b.imag]) @ coeff[2:]
    residual = x - design[:, 2:] @ coeff[2:]
    last = float(np.nanmean(residual[-100:]))
    u = summary(x)
    if min(u["closing"], np.isfinite(x[-200:-100]).sum()) < 75:
        return last, tide, None
    daily = last - float(np.nanmean(residual[-200:-100]))
    trend = float(coeff[1])
    rate = (
        float(np.sign(daily) * min(abs(daily), abs(trend)))
        if daily * trend > 0
        else 0.0
    )
    return last, tide, {"daily": daily, "trend": trend, "rate": rate, "level": last}


def generate(c, case, r, past, plan, graph):
    shift = SCENARIOS[case]
    end = len(past["t"]) - shift
    t = past["t"][end - W : end] - (3600 if case == "utc7" else 0)
    x = past["y"][end - W : end] * {"low": 0.97, "high": 1.03}.get(case, 1.0)
    with np.load(TRACE / f"{c}-{case}.npz") as frame:
        assert content(dict(frame)) == plan["hash"]
        baseline = frame["product"]
        target = frame["time"]
    assert target[0] == plan["first"] > t[-1] == plan["last"]
    lead = (target - target[0] + 900) / 3600.0
    names = (
        "traveling",
        "limited",
        "attenuate",
        "late",
        "agree",
        "reverse",
        "local",
        "rate",
        "fall",
    )
    out = {k: baseline.copy() for k in names}
    info = {}
    wave = {}
    for j in np.flatnonzero(np.isfinite(baseline[0])):
        j = int(j)
        u = x[:, j].copy()
        if case == "last":
            u[np.flatnonzero(np.isfinite(u))[-1]] *= 1.3
        level, tidal, meta = gradient(t, u, target)
        np.testing.assert_allclose(ceiling(level + tidal), baseline[:, j], atol=1.0e-5)
        if meta is not None and level > 0:
            info[j] = meta
            wave[j] = tidal
    for j, p in info.items():
        rate = p["rate"]
        level = p["level"]
        tide = wave[j]
        if rate == 0.0:
            continue
        out["local"][:, j] = ceiling(level + tide + rate)
        out["rate"][:, j] = ceiling(level + tide + rate * 3 * (-np.expm1(-lead / 75.0)))
        choices = []
        for i, q in info.items():
            path = graph[SRC[j]].get(SRC[i])
            if not path or path["m"] > 2 * 12.420601 * 3600 * 0.25:
                continue
            contrast = q["level"] - level
            if contrast * rate > 0 and abs(contrast) > max(
                5.0, 0.03 * (level + q["level"])
            ):
                choices.append((path["m"], i))
        if not choices:
            continue
        length, i = min(choices)
        contrast = info[i]["level"] - level
        agree = info[i]["daily"] * rate > 0
        transit = length / (3600 * 0.25)
        tau = max(transit, 25 * abs(contrast / rate))
        step = contrast * (-np.expm1(-lead / tau))
        lag = contrast * (-np.expm1(-np.maximum(0, lead - transit) / tau))
        assert np.max(abs(step)) <= abs(contrast) + 1.0e-6
        multiplier = np.minimum(1.0, (level + step) / level)
        assert np.all(multiplier >= 0.0)
        for key, change in {
            "traveling": step,
            "limited": 0.5 * step,
            "reverse": -step,
            "late": lag,
            "agree": step if agree else 0.0,
            "fall": step if rate < 0 else 0.0,
        }.items():
            out[key][:, j] = ceiling(level + tide + change)
        out["attenuate"][:, j] = ceiling(level + step + tide * multiplier)
        p.update(
            neighbor=SRC[i], m=length, contrast=contrast, tau=tau, agree=bool(agree)
        )
    out["time"] = target
    np.savez(TRACE / f"front-{c}-{case}.npz", **out)
    details = (
        info
        if case == "full"
        else {"changed": sum("neighbor" in row for row in info.values())}
    )
    return {"sha": content(out), "details": details, "end": int(t[-1])}


def main():
    catalog = read("catalog.json")
    plans = read("freeze.json")["cases"]
    graph, proof = topology()
    assert proof["stations"] == SRC and proof["max_m"] < 0.001
    allow = guard()
    results = {}
    for c, r in catalog["cases"].items():
        before = earlier(c, r, allow)
        results[c] = {k: generate(c, k, r, before, plans[c][k], graph) for k in MODES}
    save("front", {"graph": proof, "forecasts": results, "denied": 4 * len(results)})


if __name__ == "__main__":
    main()
