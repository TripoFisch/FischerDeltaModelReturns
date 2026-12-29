"""Strict synthetic checks before touching the bounded survey archives."""

from dataclasses import replace
from datetime import UTC, datetime

import numpy as np
from fdmr_store import ChannelMeasurement

from sv_checks import resample, subgroups
from sv_fold import Panel
from sv_guard import contrast
from sv_measure import Visit
from sv_mixing import evaluate
from sv_models import Geometry, Targets
from sv_score import selection, tables
from sv_sources import save


def examples():
    rng = np.random.default_rng(291226)
    cases = []
    counts = []
    for k in range(48):
        n = (8, 12, 20, 60)[k % 4]
        time = np.arange(n) * 5 * 86400 + int(
            datetime(2018, 1, 1, tzinfo=UTC).timestamp()
        )
        flow = np.geomspace(0.5, 150, n)
        if k % 6 == 2:
            flow = np.ceil(flow)
        width = 10.0 * flow**0.2
        area = flow**0.53 * (1 + 0.04 * (flow > 12))
        if k % 6 == 1:
            area *= np.maximum(flow / 15, 1.0) ** 0.55
        elif k % 6 == 3:
            width *= np.maximum(flow / 9, 1.0) ** 0.7
            area *= np.maximum(flow / 9, 1.0) ** 0.42
        elif k % 6 == 4:
            width = np.full_like(flow, 13.2)
        else:
            area *= np.exp(rng.normal(0, 0.15, n))
            width *= np.exp(rng.normal(0, 0.2, n))
        records = []
        for t, q, a, w in zip(time, flow, area, width, strict=True):
            m = ChannelMeasurement(int(t), q, a, w, q / a)
            records.append(
                Visit(m, "sample", "number", "simulated", "none", None, "na", "na")
            )
        check = contrast(records)
        counts.append(check["production"])
        if check["production"] not in ("single", "hinge"):
            continue
        shape = Geometry(records, 2021)
        q = np.geomspace(0.15, 280.0, 24)
        a = 1.2 * q**0.6
        w = 10.0 * q**0.2
        labels = np.where((q < min(flow)) | (q > max(flow)), "outside", "inside")
        target = Targets(np.full_like(q, 1609552800), q)
        g = Panel(str(k), shape, target, a, w, q / a, {"extreme": labels})
        original = g.forecast()
        mutation = replace(g, a=g.a * 20.0, w=g.w / 10.0, velocity=g.velocity * 0.1)
        changed = mutation.forecast()
        for name, y in original.items():
            np.testing.assert_array_equal(y, changed[name])
            assert np.isfinite(y).all()
            if name.startswith("outside") or name == "capped":
                inside = labels == "inside"
                np.testing.assert_array_equal(y[inside], original["production"][inside])
            if name in ("curve", "smooth_curve", "physical"):
                slopes = np.diff(y, axis=0) / np.diff(np.log(q))[:, None]
                assert np.min(slopes) > -1.0e-7 and np.max(slopes) < 1.0000005
                assert np.all(slopes[:, 1] < slopes[:, 0] + 1.0e-7)
        cases.append(g)
    assert len(cases) >= 35
    extra = cases[:4]
    table = tables(extra)
    selection(table)
    subgroups(extra, ("production", "single"))
    resample(table["by_site"], "single", rng)
    evaluate(extra, ("production", "single", "physical"))
    return {
        "cases": len(counts),
        "finite": len(cases),
        "methods": len(cases[0].forecast()),
        "designs": sorted(set(counts)),
        "target_geometry_independence": True,
        "tail_equality": True,
        "monotone_constraints": True,
    }


if __name__ == "__main__":
    result = examples()
    save("synthetic", result)
    print(result)
