"""Separate historical windows selected before downloading the station inputs."""

import sys

from rotterdam import BLIND, run, save

if __name__ == "__main__":
    for name in sys.argv[1:]:
        out = {}
        for p in BLIND:
            r = out[p] = run(p, name)
            print(
                name,
                p,
                [(k, round(x["rmse"]), x["n"]) for k, x in r.get("scores", {}).items()],
                flush=True,
            )
            save("held_" + name, out)
