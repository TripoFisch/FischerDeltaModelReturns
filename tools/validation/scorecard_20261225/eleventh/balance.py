"""Measure storage and salt crossing internal cuts by inventory balance."""

import sys
from unittest.mock import patch

import intrusion
import numpy as np
import rhine
from support import save

import loss


def audit(p, mode):
    native = rhine.NATIVE
    apply = intrusion.Intrusion.apply if mode == "current" else loss.exchange
    fields = []
    inventory = []
    ports = []
    info = {}

    class Track:
        def __init__(self, cells, faces, *args, **kw):
            self.obj = native(cells, faces, *args, **kw)
            info["length"] = np.array([c[-1] for c in cells])
            info["edges"] = [(a, b) for a, b, *_ in faces]

        def __getattr__(self, k):
            return getattr(self.obj, k)

        def advance(self, *args):
            res = self.obj.advance(*args)
            ports.append(np.asarray(res[2])[:, 2] - np.asarray(res[2])[:, 3])
            return res

    def spread(self, b, dt, diag, *rest):
        apply(self, b, dt, diag, *rest)
        a = np.asarray(b.areas())
        s = np.asarray(b.salinities())
        z = np.asarray(b.levels())
        inventory.append((a * s).sum(1) * info["length"])
        fields.append(
            np.column_stack(
                [
                    s * 554,
                    z[:, 2] - z[:, 3],
                    a[:, 2],
                    np.array(b.velocities())[: len(a), 2],
                ]
            )
        )

    with (
        patch.object(rhine, "NATIVE", Track),
        (
            patch.object(intrusion.Intrusion, "apply", spread)
            if mode == "current"
            else patch.object(loss, "exchange", spread)
        ),
    ):
        loss.run(p, mode)
    data = np.array(fields)[288:]
    vol = np.array(inventory)
    delta = (vol[-1] - vol[287]) / (1152 * 600)
    flux = np.array(ports)[288:].mean(0) / 600
    assert abs(delta.sum() - flux.sum()) < 1e-6
    cuts = {}
    # Include ports attached upstream of the cut in each cumulative budget.
    for i in (5, 13, 20, 22, 23, 26, 30, 33, 36):
        nodes = set(range(i))
        for a, b in info["edges"]:
            if a in nodes and b >= 55:
                nodes.add(b)
        cuts[i] = float(
            flux[0] + (flux[2] if 55 in nodes else 0) - delta[list(nodes)].sum()
        )
    save(
        f"balance_{mode}_{p}",
        {
            "edges": info["edges"],
            "mean": data.mean(0).tolist(),
            "fields": "upper middle lower chloride mg/L, lower depth area, axial velocity at face of same index (trunk only)",
            "p95": np.percentile(data[:, :, 2], 95, axis=0).tolist(),
            "thin": (data[:, :, 3] < 0.1).sum(0).tolist(),
            "stored": delta.tolist(),
            "ports": flux.tolist(),
            "flux_psu_m3s": cuts,
        },
    )


if __name__ == "__main__":
    audit(sys.argv[1], sys.argv[2])
