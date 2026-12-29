"""Receipt, gauge-scale and relaxation sensitivity of the new regional diagnostics."""

import sys

import numpy as np

from flushing import clocks
from memory import half
from partition import (
    CASES,
    ST,
    TARGET,
    H,
    content,
    inputs,
    previous,
    read,
    save,
    sources,
)
from propagation import links

TESTS = {
    "nominal": (0, 1.0),
    "six": (6, 1.0),
    "day": (24, 1.0),
    "down": (0, 0.97),
    "up": (0, 1.03),
}
DIR = ST / "resilience"


def challenge(t, y, base):
    eligible = []
    for u in y.T:
        mask = np.isfinite(u) & (t > t[-1] - 7 * 86400)
        eligible.append(
            bool(
                len(np.unique((t[-1] - t[mask]) // 3600)) >= 126
                and t[mask][-1] >= t[-1] - 10800
                and np.ptp(u[mask]) > 0
            )
        )
    groups, values = links(t, y, base, eligible)
    q, alternate, edge, info = clocks(t, y, groups, values)
    change = half(t, TARGET + int(t[0]) + 7 * 86400, y, base, eligible)
    result = {}
    initial = values[0]
    inner = alternate["internal"]
    # Interior and saline ends are disjoint.
    retained = (1.0 - q) * edge
    tol = np.maximum(5.0, 0.03 * values[4])
    signal = (values[5] > tol) & (base[:672].std(0) > tol)
    alternatives = {
        "main": inner,
        "flat": q,
        "floor": np.maximum(inner, np.exp(-H[:, None] / 24.841202)),
        "capped": np.minimum(inner, q),
        "signal": np.where(signal, inner, q),
    }
    result["fade"] = np.maximum(0.0, base + q * initial)
    for name, w in alternatives.items():
        corrected = np.maximum(0.0, base + (w + retained) * initial)
        result[name] = np.maximum(0.0, corrected + change)
    return result, {
        "eligible": eligible,
        "inside": len(info),
        "edge": np.flatnonzero(edge).tolist(),
    }


def generate():
    DIR.mkdir(exist_ok=True)
    proof = {}
    for c in CASES:
        t, y, _names = inputs(c)
        precedent = previous("flushing", c)
        proof[c] = {}
        for key, (h, factor) in TESTS.items():
            n = len(t) - 4 * h
            train = y[:n] * factor
            fields, info = challenge(
                t[:n],
                train,
                precedent["base"]
                if "base" in precedent
                else previous("partition", c)["base"],
            )
            if key == "nominal":
                np.testing.assert_allclose(
                    fields["main"], precedent["internal_head"], atol=1.0e-6
                )
            fields["held"] = train[-1]
            fields["time"] = t[-1] + TARGET
            proof[c][key] = {
                "input": content({"t": t[:n], "y": train}),
                "prediction": content(fields),
                "end": int(t[n - 1]),
                "details": info,
            }
            np.savez(DIR / (c + key + ".npz"), **fields)
    save("resilience-predictions", proof)


def evaluate():
    proof = read("resilience-predictions.json")
    records = read("flushing.json")["rows"]
    out = []
    daily = []
    for c in CASES:
        _, _, path, _ = sources(c)
        with np.load(path) as z:
            y, t, names = z["actual"], z["t"], z["names"].tolist()
        for tag in [*TESTS, "target97", "target103"]:
            key = tag if tag in TESTS else "nominal"
            with np.load(DIR / (c + key + ".npz")) as z:
                p = dict(z)
            assert content(p) == proof[c][key]["prediction"]
            assert np.array_equal(t, p.pop("time"))
            p["held"] = np.broadcast_to(p["held"], y.shape)
            scale = {"target97": 0.97, "target103": 1.03}.get(tag, 1.0)
            mask = proof[c][key]["details"]["eligible"]

            def compute(x, target, valid):
                return np.sqrt(
                    np.sum(np.where(valid, x - target, 0.0) ** 2, axis=0)
                    / np.maximum(valid.sum(0), 1)
                )

            for lead, period in {
                "whole": H <= 336,
                "five": H <= 120,
                "week2": H > 168,
                "d14": H > 312,
            }.items():
                previous_rows = {
                    r["index"]: r
                    for r in records
                    if r["case"] == c and r["band"] == lead
                }
                valid = np.isfinite(y) & period[:, None]
                n = valid.sum(0)
                assert set(np.flatnonzero(n >= 24)) == set(previous_rows)
                methods = ["main", "held", "fade"] if tag != "nominal" else list(p)
                values = {arm: compute(p[arm], y * scale, valid) for arm in methods}
                for j, r in previous_rows.items():
                    assert r["station"] == names[j] and int(n[j]) == r["n"]
                    if tag == "nominal":
                        np.testing.assert_allclose(
                            values["main"][j], r["rms"]["internal_head"], atol=2.0e-5
                        )
                        np.testing.assert_allclose(
                            values["fade"][j], r["rms"]["fade"], atol=2.0e-5
                        )
                    out.append(
                        [
                            c,
                            j,
                            lead,
                            tag,
                            bool(mask[j]),
                            int(n[j]),
                            *[
                                round(float(values[a][j]), 5)
                                if a in values and np.isfinite(values[a][j])
                                else None
                                for a in (
                                    "main",
                                    "fade",
                                    "held",
                                    "floor",
                                    "capped",
                                    "signal",
                                    "flat",
                                )
                            ],
                        ]
                    )
            if tag == "nominal":
                for d in range(14):
                    v = np.isfinite(y) & ((H > d * 24) & (H <= (d + 1) * 24))[:, None]
                    scores = {a: compute(p[a], y, v) for a in ("main", "fade", "held")}
                    keep = (v.sum(0) >= 24) & np.isfinite(scores["held"])
                    daily.append(
                        [
                            c,
                            d + 1,
                            int(keep.sum()),
                            int(v[:, keep].sum()),
                            *[float(e[keep].mean()) for e in scores.values()],
                        ]
                    )
    save(
        "resilience",
        {
            "header": "case index band sensitivity fit count main fade held floor capped signal flat",
            "rows": out,
            "daily_header": "case day sites readings main fade held",
            "daily": daily,
        },
    )


if __name__ == "__main__":
    if len(sys.argv) == 1:
        generate()
    else:
        evaluate()
