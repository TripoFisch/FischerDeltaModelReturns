"""Rerun the previous early experiment, changing only the initialization operator."""

import json
import shutil
import sys
from pathlib import Path
from unittest.mock import patch

import early
import network
from flow_map import MODES, history, transfer
from memory import SITES, digest
from trace_heat import KEYS

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "delta_heat_sources_20261230"


def run(key, work, root, out, db):
    assert key in KEYS
    reference = json.loads((OLD / "initialization.json").read_bytes())["records"][key]
    controls = json.loads((OLD / "results.json").read_bytes())["records"][key]["meta"]
    for suffix in (".json", ".npz"):
        src = root / "heatsources" / (key + suffix)
        if suffix == ".npz":
            assert digest(src) == controls["arrays"]
        else:
            assert json.loads(src.read_bytes()) == controls
        shutil.copyfile(src, out / src.name)
    base_loader = early.load
    info = {"operators": []}
    channels = {}

    def case(*args):
        data = base_loader(*args)
        _, sha, cfg, _, g, *_ = data
        assert sha == reference["water"]
        channels.update({s["site"]: g.channel_ids.index(s["channel"]) for s in cfg["temp_checks"]})
        info["grid"] = g
        return data

    def maps(net, water, at):
        g = info.pop("grid")
        assert g.net is net
        ops, a, b, c, x, y = history(g, water, at)
        info["ports"] = {"in": x, "out": y}
        info["flows"] = {
            s: {
                "arrival": float(a[j]),
                "departure": float(b[j]),
                "exchange": float(c[j]),
                "fraction": float(c[j] / a[j]) if a[j] > 0 else 0.0,
            }
            for s, j in channels.items()
        }
        return ops

    def solver(ops, volumes, anchors, mode):
        pos = [a for a, _, _ in anchors]
        vals = [v for _, v, _ in anchors]
        field, err = transfer(ops[mode], pos, vals)
        info["operators"].append(
            {
                "method": mode,
                "gap": err,
                "indices": pos,
                "changes": {s: float(field[channels[s]]) for s in SITES},
            }
        )
        return field[: len(volumes)]

    with (
        patch.object(early, "load", case),
        patch.object(early, "connections", maps),
        patch.object(early, "MODES", MODES),
        patch.object(network, "infer", solver),
    ):
        early.run(key, work, root, out, db)

    path = out / (key + "-early.json")
    data = json.loads(path.read_bytes())
    for k in ("water", "issue", "warm_start", "restart", "first_score", "early", "late", "donors"):
        assert data[k] == reference[k]
    for row, old in zip(data["folds"], reference["folds"], strict=True):
        for k in ("group", "targets", "donors"):
            assert row[k] == old[k]
    info["channels"] = channels
    data["direction"] = info
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    print(key, "checked", flush=True)


if __name__ == "__main__":
    run(sys.argv[1], *map(Path, sys.argv[2:]))
