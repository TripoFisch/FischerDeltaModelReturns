"""Recover public node and channel labels from verified development graphs."""
import json
import pickle
import sys
from pathlib import Path

from shear_score import W, X, CASES, digest


def lookup(day, folder):
    src = (X / "season/09-18" if day == "09-18" else W if day == "11-19" else W / day) / "network.pickle"
    assert digest(src) == CASES[day]["water_sha256"]
    with src.open("rb") as f:
        g, _, _, _z = pickle.load(f)
    data = json.loads((folder / (day + ".json")).read_bytes())
    nodes = {k: str(g.node_ids[m["counts"]["node_index"]])
             for k, m in data["checks"].items() if "counts" in m}
    return {"peaks": nodes, "linked": [{"index": j, "label": str(k),
            "up": str(g.node_ids[g.net.up[j]]), "down": str(g.node_ids[g.net.down[j]])}
            for j, k in enumerate(g.channel_ids) if isinstance(k, tuple)]}


if __name__ == "__main__":
    print(json.dumps({d: lookup(d, Path(sys.argv[1])) for d in sys.argv[2:]}, indent=1))
