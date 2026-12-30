"""Calibration from withheld whole issues within the elapsed training history."""

from pathlib import Path
import sys
from support import TARGETS, earlier, observed, report, load, output
from pool import weights, predict, mixture

RAW = {
    "add": "partial",
    "ratio": "partial",
    "site_add": "partial",
    "adaptive_add": "adaptive",
}


def omitted(train):
    radii = []
    for p in train:
        other = [q for q in train if q["key"] != p["key"]]
        assert other and all(q["origin"] != p["origin"] for q in other)
        r, _ = predict(other, p["site"], inner=True)
        radii.append(r)
    return radii


def calibrated(train, site, radii):
    full, proof = predict(train, site)
    shared = weights(train, lambda _: True)
    same = weights(train, lambda p: p["site"] == site)
    f = proof["partial_weight"]
    ans = {k: full[k] for k in ("previous", "base", "hold", "partial", "adaptive")}
    increments = {}
    ratio_ok = all(r["partial"] > 0 for r in radii)
    for k, mode in RAW.items():
        weight = shared if k != "site_add" else f * same + (1.0 - f) * shared
        ratio = k == "ratio" and ratio_ok
        data = [
            {"previous": p["previous"] / r[mode] if ratio else p["previous"] - r[mode]}
            for p, r in zip(train, radii, strict=True)
        ]
        extra = mixture(data, weight)
        increments[k] = extra
        ans[k] = max(0.0, full[mode] * extra if ratio else full[mode] + extra)
    return ans, dict(corrections=increments, ratio_ok=ratio_ok)


def run(rows):
    calls, audit = [], []
    memo = {}
    for r in rows:
        if r["key"] not in TARGETS:
            continue
        prior = earlier(rows, r)
        k = (r["key"], r["band"])
        if k not in memo:
            memo[k] = omitted(prior)
        radius, proof = calibrated(prior, r["site"], memo[k])
        audit.append(
            dict(start=r["key"], band=r["band"], site=r["site"], radii=radius, **proof)
        )
        calls.append(observed(r, radius))
    out = report(calls, audit)
    wins = {}
    for name, base in RAW.items():
        wins[name] = [
            k for k, v in out["dates"].items() if v[name]["score"] < v[base]["score"]
        ]
        out["passed"][name] &= len(wins[name]) >= 3
    out["wins_over_raw"] = wins
    return out


if __name__ == "__main__":
    output(run(load(*map(Path, sys.argv[1:]))))
