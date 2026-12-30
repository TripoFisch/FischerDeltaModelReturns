"""Recompute all products offline. Verify source checksums, folds and physics."""

import json
import sys
from pathlib import Path

import benches
import earlier
import mapped
import numpy as np
import ramp
import regime
import sections
from basis import PREVIOUS, STUDY, D
from fetch import digest
from score import save


def check(lift, sensors, cache, out):
    if not __debug__:
        raise SystemExit("Enable assertions")
    assert out.is_dir() and not out.resolve().is_relative_to(D.parents[2])
    comparisons = 0
    for amount in [0, 20, 1000]:
        for h in [0.3, 2.0, 4.5]:
            for rise in [0.0, 0.1, 1.0, 4.0]:
                shape = (50.0, float(amount), 2.0, rise)
                w, a, q = ramp.strips(h, *shape)
                assert min(w, a, q) > 0
                assert np.allclose(
                    [w, a, q], ramp.at(q, 2, shape), rtol=1e-8, atol=1e-8
                )
                if rise:
                    z = (np.arange(4096) + 0.5) / 4096 * rise + 2.0
                    assert np.isclose(
                        q,
                        50 * h ** (5 / 3)
                        + amount * np.mean(np.maximum(h - z, 0) ** (5 / 3)),
                        rtol=1e-6,
                    )
                else:
                    reference = benches.solve(q, *shape[:3], [1.0, 1.0])
                    assert np.allclose(reference, [w, a, q / a])
                comparisons += 1
    products = [
        "sources",
        "entrances",
        "overlap",
        "duration",
        "sections",
        "geometry",
        "ramps",
        "earlier",
    ]
    mapped.simulate(lift, sensors, cache, out)
    regime.rollout(lift, sensors, cache, out)
    sections.survey(lift, cache, out)
    benches.check(out, out)
    ramp.replay(out, out)
    earlier.evaluate(cache, out, out)
    for name in products:
        p = name + ".json"
        assert digest(D / p) == digest(out / p), name
    counts = 0
    for group in [
        json.loads((D / "entrances.json").read_bytes()),
        *json.loads((D / "duration.json").read_bytes())["tests"].values(),
    ]:
        original = json.loads((STUDY / "transfer.json").read_bytes())["65"]
        for day, results in group["dates"].items():
            for entry in results.values():
                for key, (fp, fn) in entry.items():
                    r = original[day]["groups"][key]
                    assert 0 <= fp <= r["n"] - r["water"] and 0 <= fn <= r["water"]
                    counts += 1
    predictions = 0
    records = json.loads((D / "sections.json").read_bytes())["records"]
    for field in ("geometry", "ramps"):
        data = json.loads((D / (field + ".json")).read_bytes())
        for mode in ("all", "closure"):
            for i, v in data[mode]["tests"].items():
                r = records[i]
                assert r["local"][:4] == v["year"]
                if field == "geometry":
                    points = data[mode]["folds"][v["year"]]["training"]
                    assert all(records[t]["local"][:4] != v["year"] for t in points)
                for w, a, u in v["predicted"].values():
                    assert min(w, a, u) > 0 and abs(a * u - r["flow"]) < 1e-7
                    predictions += 1
    m = {
        "section_cases": comparisons,
        "positions": counts,
        "predictions": predictions,
        "older": {
            p.parent.name: digest(p)
            for p in [STUDY / "verified.json", PREVIOUS / "verified.json"]
        },
        "sha256": {
            p.name: digest(p)
            for p in sorted(D.iterdir())
            if p.suffix in (".json", ".py") and p.name != "verified.json"
        },
    }
    if (D / "verified.json").is_file():
        assert m == json.loads((D / "verified.json").read_bytes())
    save(out, "verified.json", m)
    print("Matched", len(products), comparisons, counts, predictions)


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))
