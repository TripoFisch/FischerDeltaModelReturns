"""Drive energy-gradient and harmonic-pressure trials against the same null."""

import os
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np

import mesh_trial
import path_trial
from breach import save
from liberty_test import BASE, layout

CONTROL = "headzero"


def edit(net, h, name):
    fine = name in ("headfine", "meanfine")
    rec = (
        mesh_trial.edit(net, h, "meshfull")
        if fine
        else path_trial.experiment(net, h, "lengthref")
    )
    which = {"headup": (309,), "headdown": (310,)}.get(name, (309, 310))
    mask = np.zeros(len(net.channels), dtype=int)
    for number in which:
        k = net.channel_ids.index(number)
        mask[k] = 0 if name == CONTROL else (2 if name.startswith("mean") else 1)
        rec[str(number)]["pressure_mode"] = int(mask[k])
    os.environ["RESEARCH_PRESSURE"] = "".join(map(str, mask))
    return rec


def launch(pkg, c, name):
    base = path_trial.Endpoints
    parent = layout.trial

    class Verified(base):
        def configure(self, net, h, specs):
            s = os.environ["RESEARCH_PRESSURE"]
            os.environ["RESEARCH_PRESSURE"] = s.ljust(len(net.channels), "0")
            assert len(s) <= len(net.channels)
            super().configure(net, h, specs)

    def history(case, w, *_):
        original = np.load(Path("pair" + BASE) / "volume.npy", mmap_mode="r")
        ref = np.array(original[0], dtype=float)
        actual = np.array(w.volume[0], dtype=float)
        err = float(np.max(abs(actual - ref) / np.maximum(ref, 1)))
        save(case + "-" + name + "-grid.json", dict(relative=err))
        assert err <= 1.0e-6

    def tracked(*args, **kw):
        return parent(*args, **kw, history=history)

    with (
        patch.object(path_trial, "Endpoints", Verified),
        patch.object(layout, "trial", tracked),
    ):
        path_trial.run(pkg, c, name, build="pressure", edit=edit, control_name=CONTROL)


if __name__ == "__main__":
    launch(Path(sys.argv[1]), sys.argv[2], sys.argv[3])
