"""One process per strip test. Validate all adaptive valve endpoints."""

from pathlib import Path
import sys, json, os
from unittest.mock import patch
import numpy as np
import fdmr_py
from fdmr_plugins.dsm2 import operate
import coupled, valve_trial
from sherman import HERE, SCR, save

TESTS = {
    "unity": [],
    "minref": [],
    "min301": [],
    "minboth": [],
    "strip301": [301],
    "stripboth": [296, 301],
}


def launch(c, arm, edit=None):
    assert Path(fdmr_py.__file__).resolve().parent == SCR / "split/build/valve"
    if arm != "unity":
        os.environ["DELTA_RESEARCH_VALVE"] = "minimum"
    else:
        os.environ.pop("DELTA_RESEARCH_VALVE", None)
    selected = [] if edit else TESTS[arm]
    mask = json.loads((HERE / "habitat.json").read_text())["routes"]
    base = operate.solver
    checks = []

    def configure(net, h, specs, *a, **kw):
        factors = np.ones(len(net.channel_ids))
        for number in selected:
            factors[net.channel_ids.index(number)] = mask[str(number)]["open_fraction"][
                "positive"
            ]
        os.environ["SHERMAN_ACTIVE_WIDTH"] = ",".join(str(x) for x in factors)
        sv = valve_trial.Endpoints(base(net, h, specs, *a, **kw))
        sv.configure(net, h, specs)
        checks.append(sv)
        return sv

    def physical(net, h, mode):
        if edit:
            return edit(net, h, mode)
        return dict(
            flow_fractions={
                number: mask[str(number)]["open_fraction"]["positive"]
                for number in selected
            },
            vegetation=coupled.edit(
                net, h, {"min301": "reed", "minboth": "bothreed"}.get(arm, "original")
            ),
        )

    with patch.object(operate, "solver", configure):
        coupled.run(c, arm, physical)
    used = [k for k in checks if k.records]
    assert len(used) == 1
    with (
        patch.object(valve_trial, "save", save),
        patch.object(valve_trial, "HERE", SCR),
    ):
        used[0].check(c, arm)
    law = json.loads((HERE / f"{c}-{arm}-law.json").read_text())
    if arm != "unity":
        assert not (law["negative"] or law["bad"])
    source = "original" if arm in ("unity", "minref") else "minref"
    comparison = {}
    for postfix, keys in [
        ("", ("t", "y")),
        ("-water", ("count", "settings", "initial", "flux", "volume")),
    ]:
        with (
            np.load(SCR / f"{c}-{arm}{postfix}.npz") as a,
            np.load(SCR / f"{c}-{source}{postfix}.npz") as b,
        ):
            for k in keys:
                if arm == "unity" or k == "t":
                    np.testing.assert_array_equal(a[k], b[k])
                comparison[k] = int((a[k] != b[k]).sum())
    save(f"{c}-{arm}-match.json", dict(source=source, differences=comparison))
    print(c, arm, "counterfactual", comparison, flush=True)


if __name__ == "__main__":
    launch(*sys.argv[1:])
