"""Repeat field controls for a longer equilibration limit, immutable primary record."""

import sys, pandas as pd, numpy as np
import world
from world import HERE
from world_summary import load

step = world.step


def run(dx, arm, begin, end):
    r = load()
    ref = r[(r.arm == arm) & (r.grid == dx) & (r.extension == 0.0)].set_index("case")
    rows = []
    for x in world.tables().itertuples():
        if not begin <= x.case <= end:
            continue
        history = {}

        def record(*args):
            periods = step(*args)
            if periods > 0:
                q = args[-4]
                stop = min(periods, 160)
                assert abs(q[stop - 1, 1] - ref.loc[x.case, "predicted"]) < 1.0e-6
                history.update(
                    reference=q[stop - 1, 1],
                    first=stop,
                    initial_drift=q[stop - 1, 9],
                    launch_movement=q[stop - 1, 10],
                    final_movement=q[periods - 1, 10],
                )
            return periods

        world.step = record
        d = world.test(x, dx, 0, arm, cycles=640)
        d.update(**history)
        print(x.case, d.get("cycles"), d.get("stable"), d.get("error"), flush=True)
        rows.append(d)
    pd.DataFrame(rows).to_csv(HERE / f"settling-{dx}-{arm}-{begin}.csv", index=False)


if __name__ == "__main__":
    run(*map(int, sys.argv[1:]))
