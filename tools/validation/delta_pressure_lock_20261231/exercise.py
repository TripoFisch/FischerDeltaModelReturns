"""Standalone conformance checks for the isolated pressure correction."""
from __future__ import annotations

import argparse
from dataclasses import replace
from pathlib import Path

import numpy as np

from candidate import apply
from forward_issue import HERE, MODELS, prepare, save, sf


def exercise(root, destination):
    record = sf.read(HERE / "future-lock.json")
    created = record["created"]
    source = root / "issue/issue-inputs.json"
    sf.require(sf.digest(source) == record["source"], "source seal")
    counts = {}
    for model in MODELS:
        issue, _, expected, inp, values, checks = prepare(root, model, created)
        baseline = values["control"].copy()
        original = baseline.copy()
        path = root/"sealed"/(model+".npz")
        sf.require(sf.digest(path) == record["trials"][model]["sha256"], "trace seal")
        with np.load(path) as z:
            for name in values:
                np.testing.assert_allclose(values[name], z[name], rtol=0, atol=1e-12)
        blocked = [
            ("disabled", inp, created, False),
            ("missing", None, created, True),
            ("source", replace(inp, sources=replace(expected, pressure="unrelated")), created, True),
            ("source", replace(inp, sources=replace(expected, model="other")), created, True),
            ("source", replace(inp, sources=replace(expected, datum="other")), created, True),
            ("source", replace(inp, sources=replace(expected, pressure_units="Pa")), created, True),
            ("clock", replace(inp, initialized=issue+3600), created, True),
            ("clock", replace(inp, initialized=inp.initialized-43200), created, True),
            ("clock", replace(inp, cutoff=issue-900), created, True),
            ("clock", inp, issue+4*3600, True),
            ("receipt", replace(inp, received=inp.received[:-1]), created, True),
            ("receipt", replace(inp, received=(created+1,)*6), created, True),
            ("receipt", replace(inp, input_sha256=""), created, True),
            ("station", replace(inp, distances_km=41.), created, True),
            ("sequence", replace(inp, observation_time=inp.observation_time+900), created, True),
            ("sequence", replace(inp, hourly_time=inp.hourly_time[::-1]), created, True),
            ("extent", replace(inp, forecast_hpa=inp.forecast_hpa[:-1]), created, True),
            ("extent", replace(inp, forecast_hpa=inp.forecast_hpa*np.nan), created, True),
            ("lookback", replace(inp, earlier_hpa=np.r_[inp.earlier_hpa[:-1], np.nan]), created, True),
            ("lookback", replace(inp, earlier_hpa=np.r_[np.full(360, np.nan), inp.earlier_hpa[360:]]), created, True),
            ("range", replace(inp, forecast_hpa=inp.forecast_hpa*100), created, True),
            ("range", replace(inp, earlier_hpa=inp.earlier_hpa*100), created, True),
            ("malformed", replace(inp, distances_km=None), created, True),
        ]
        for reason, payload, release, enabled in blocked:
            result, status = apply(baseline, issue, release, expected, payload, enabled=enabled)
            sf.require(result is baseline and status == reason, reason+" got "+status)
            np.testing.assert_array_equal(original, baseline)
        flat = replace(inp, earlier_hpa=np.full(673, 1010.), forecast_hpa=np.full(337, 1010.))
        constant, status = apply(baseline, issue, created, expected, flat, enabled=True)
        sf.require(status == "applied", "constant")
        np.testing.assert_array_equal(constant, baseline)
        shifted = replace(inp, earlier_hpa=inp.earlier_hpa+2., forecast_hpa=inp.forecast_hpa+2.)
        shifted_result, _ = apply(baseline+3., issue, created, expected, shifted, enabled=True)
        np.testing.assert_allclose(shifted_result-3., values["direct"], atol=1e-12, rtol=0)
        higher = replace(flat, forecast_hpa=np.r_[1010., np.full(336, 1011.)])
        higher_level, _ = apply(baseline, issue, created, expected, higher, enabled=True)
        np.testing.assert_allclose(higher_level[3:]-baseline[3:], -100/(1025*9.80665), atol=1e-12, rtol=0)
        np.testing.assert_array_equal(original, baseline)
        counts[model] = dict(fallback=len(blocked), forecast_unchanged=True, original_verified=True,
                             constant=True, sign=True, offset=True, bounds=checks["run"])
    save(destination, dict(tests=counts, receipt=sf.digest(HERE/"future-lock.json")))
    print(counts)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("destination", type=Path)
    exercise(**vars(p.parse_args()))
