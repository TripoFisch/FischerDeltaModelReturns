"""Paired, completely coupled checks. Use one process per scenario."""

from pathlib import Path
import os
import sys
from unittest.mock import patch

import fdmr_py
import numpy as np
from breach import resistance
from liberty_test import BASE, control, layout, Endpoints, read, HERE

DESIGN = {
    "lengthref": ((), (309, 310)),
    "lengthmass": (("mass",), (309, 310)),
    "lengthdrag": (("drag",), (309, 310)),
    "lengthboth": (("mass", "drag"), (309, 310)),
    "lengthabove": (("mass", "drag"), (309,)),
    "lengthbelow": (("mass", "drag"), (310,)),
}


def experiment(net, h, name):
    terms, selection = DESIGN[name]
    original = list(net.channels)
    records = resistance.apply(net, h, "path", ids=selection)
    paths = np.ones(len(original))
    for ch in selection:
        k = net.channel_ids.index(ch)
        entry = records[str(ch)]
        if "drag" not in terms:
            net.channels[k] = original[k]
        if "mass" in terms:
            paths[k] = entry["mapped_m"] / entry["native_m"]
        entry.update(ordinal=k, used_n=net.channels[k][3], acceleration=paths[k])
    os.environ["RESEARCH_LENGTH_RATIOS"] = ",".join(map(str, paths.tolist()))
    return records


def run(pkg, c, name, build="inertia", edit=experiment, control_name="lengthref"):
    assert (
        Path(fdmr_py.__file__).resolve().parent
        == Path(os.environ["RESEARCH"]) / "build" / build
    )
    control(c)
    os.environ["DELTA_RESEARCH_VALVE"] = "minimum"

    class Validated(Endpoints):
        def configure(self, net, h, specs):
            # Expansion adds two Cosumnes reaches. They keep unit factors.
            p = os.environ.get("RESEARCH_LENGTH_RATIOS")
            if p is not None:
                size = len(p.split(","))
                assert net.channel_ids[:size] == ids
                os.environ["RESEARCH_LENGTH_RATIOS"] = p + ",1" * (
                    len(net.channels) - size
                )
            super().configure(net, h, specs)

    ids = []

    def select(net, h, _opening):
        ids[:] = net.channel_ids
        result = edit(net, h, name)
        p = net.pool_names.index("liberty")
        return dict(
            mode=name, geometry=result, ports=[dict(column=net.pool_columns[p][0])]
        )

    def verify():
        evidence = read(HERE / (c + "-" + control_name + "-error.json"))
        for key in ("y", "volume", "flow"):
            assert evidence["paired"][key]["max"] == 0
        assert evidence["first_settings"] is None
        assert evidence["first_split"] is None

    if name != control_name:
        verify()
    with (
        patch.object(layout, "Steps", Validated),
        patch.object(layout.fixed_ports, "apply", select),
    ):
        layout.trial(pkg, c, name, base=BASE, tol=1.0e-4, collect=True, opening=name)
    if name == control_name:
        verify()
    checks = read(HERE / (c + "-" + name + "-law.json"))
    assert not (checks["negative"] or checks["bad"])


if __name__ == "__main__":
    run(Path(sys.argv[1]), sys.argv[2], sys.argv[3])
