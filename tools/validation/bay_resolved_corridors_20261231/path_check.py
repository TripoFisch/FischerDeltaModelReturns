"""Are the straight Delta lines zero-width because two corners were joined?"""

import json
from collections import Counter
from pathlib import Path

from acquire import ensure
from audit import save
from boundary_check import identified
from boundary_map import catalogue, pressure
from boundary_path import compounds, location, paths
from corridor_flux import setup
from corridor_inputs import parser


def report(env):
    c = catalogue(env, env.a.delta.resolve())
    records, chains = paths(env, c)
    runs = {}
    for key, allowed in {
        "strict": {"exact_edge", "strict"},
        "relaxed": {"exact_edge", "strict", "nearby"},
    }.items():
        sets = compounds(env, c, records, chains, allowed)
        ts, local, storage = pressure(env, c, sets)
        runs[key] = identified(env, c, sets, ts, local, storage)
    earlier = json.loads(env.a.boundary.read_text())
    ensure(earlier["edges"] == c.roles, "earlier role mismatch")
    groups = {}
    for key in ("basin_suisun", "basin_south"):
        peak = earlier["pressure"][key]["element"]["peaks"]
        indices = [r["node"] for r in peak]
        groups[key] = location(env, indices)
    return {
        "status": dict(Counter(r["status"] for r in records)),
        "paths": records,
        "controls": runs,
        "other": groups,
    }


if __name__ == "__main__":
    p = parser()
    p.add_argument("--delta", required=True, type=Path)
    p.add_argument("--region", required=True, type=Path)
    p.add_argument("--boundary", required=True, type=Path)
    a = p.parse_args()
    save(a.out, report(setup(a)))
