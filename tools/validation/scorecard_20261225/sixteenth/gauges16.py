"""Extract full six-minute model histories at the independent USGS sites."""

import sys
from unittest.mock import patch

import inlet
import outer
import parent
from gates import read
from support import save

import shelf16


def history(scale, mode):
    prefix = "" if mode == "control" else mode + "_"
    k = (
        prefix
        + "ocean_fixed-wide-audit-inverse-field-turn-pressure-advect-direction_sandy_"
        + str(scale)
    )
    ref = read(k)
    sites = ref["checks"]["independent"]
    sample = [r["cell"] for r in sites.values()]
    trial = inlet.trial
    frames = []

    def trace(*args):
        previous = inlet.solve

        def record(cfg):
            n = len(cfg["probes"])
            z, d = previous(dict(cfg, probes=cfg["probes"] + sample))
            frames.append(z[:, n:])
            return z[:, :n], d

        with patch.object(inlet, "solve", record):
            trial(*args)

    def compare(name, row):
        assert row == read(name)

    with (
        patch.object(inlet, "trial", trace),
        patch.object(outer, "save", compare),
        patch.object(parent, "save", compare),
        patch.object(shelf16, "save", compare),
    ):
        if mode == "control":
            parent.run("sandy", scale)
        else:
            shelf16.run("sandy", scale, mode)
    assert len(frames) == 2
    values = frames[1][240:]
    for j, s in enumerate(sites):
        assert abs(max(values[:, j]) - sites[s]["model_m"]) < 1e-10
    save(
        f"gauges_{mode}_{scale}",
        {
            "first": "2012-10-29T06:00:00Z",
            "step": 360,
            "series": {s: values[:, j].tolist() for j, s in enumerate(sites)},
        },
    )


if __name__ == "__main__":
    history(int(sys.argv[1]), sys.argv[2])
