"""Capture the endpoint sections used by the hydraulic solver and replay the verified restarts."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import warm
from fdmr_plugins.dsm2 import operate
from rebuild import receipt, water_check
from rebuild import shadow_transport as shadow


def prepare(pkg, case):
    historical = json.loads(warm.record_for(case).read_bytes())
    proof = receipt(case)
    assert historical["own_water_sha256"] == proof["original_water"]
    # Keep the old input, holdout and restart hashes. Match the paired
    # hydraulic fields to the repaired baseline, not the earlier transport.
    expected = dict(historical, own_water_sha256=proof["water"])
    checkfile = Path(case + "-expected.json")
    checkfile.write_text(json.dumps(expected))
    original = operate.solver
    base = shadow.prepare
    captured = {}

    def remember(*a, **kw):
        captured["sv"] = original(*a, **kw)
        return captured["sv"]

    def endpoint(tf, first, net, run, e, points, *args, **kwargs):
        ids = [379, 383, 418, 419, 420, 115, 117, 489, 490]
        indices = [net.channel_ids.index(c) for c in ids]
        z = np.stack([points.z[j][:, [0, -1]] for j in indices], axis=1)
        q = np.stack([points.q[j][:, [0, -1]] for j in indices], axis=1)
        lengths = [net.channels[j][2] for j in indices]
        areas = np.empty_like(z, dtype=float)
        widths = np.empty_like(areas)
        for k, j in enumerate(indices):
            for end in (0, 1):

                def section_delta(delta, j=j, k=k, end=end):
                    s = (len(net.channels[j][4]) - 1) * end
                    return np.array(
                        [
                            captured["sv"].area(j, s, float(level) + delta)
                            for level in z[:, k, end]
                        ]
                    )

                areas[:, k, end] = section_delta(0)
                widths[:, k, end] = (
                    section_delta(0.001) - section_delta(-0.001)
                ) / 0.002
        assert np.all(areas > 0) and np.isfinite(areas).all()
        assert np.all(widths > 0)
        t = run.t0 + np.arange(len(q)) * 300
        np.savez_compressed(
            case + "-faces.npz",
            t=t,
            ids=ids,
            z=z,
            q=q,
            area=areas,
            width=widths,
            length=lengths,
        )
        return base(tf, first, net, run, e, points, *args, **kwargs)

    with (
        patch.object(warm, "record_for", lambda _: checkfile),
        patch.object(operate, "solver", remember),
        patch.object(shadow, "prepare", endpoint),
    ):
        warm.prepare(pkg, case)
    w, *_ = warm.load(case)
    water_check(w, proof)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]).resolve(), sys.argv[2])
